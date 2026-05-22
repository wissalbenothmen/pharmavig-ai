import uuid
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_user
from app.database import get_db
from app.models import Case, CaseCoding, Product, SignalAlert, SignalMetric, User
from app.services.ai_service import compute_prr, compute_ror

router = APIRouter(prefix="/api/v1/signals", tags=["signals"])

STAFF_ROLES = {"pv_officer", "safety_scientist", "regulatory_affairs", "qppv", "db_manager", "it_admin"}


class AlertStatusUpdate(BaseModel):
    status: str
    reason: Optional[str] = None


class SignalMetricOut(BaseModel):
    id: str
    product_id: str
    pt_code: str
    case_count: int
    prr: Optional[float]
    ror: Optional[float]
    ror_lower_ci: Optional[float]
    ror_upper_ci: Optional[float]
    threshold_met: str
    computed_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SignalAlertOut(BaseModel):
    id: str
    product_id: str
    product_name: Optional[str] = None
    pt_code: str
    pt_text: str
    first_detected: datetime
    prr: Optional[float]
    ror: Optional[float]
    n: int
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
@router.post("/compute-metrics")
async def compute_metrics(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in STAFF_ROLES:
        raise HTTPException(403, "Insufficient permissions")

    # Get all products
    products_result = await db.execute(select(Product).where(Product.is_active == True))
    products = products_result.scalars().all()

    # Total cases across all products (for background)
    total_all_result = await db.execute(select(func.count(Case.id)))
    total_all = total_all_result.scalar() or 1

    metrics_created = 0
    alerts_created = 0

    for product in products:
        # Total cases for this product
        prod_cases_result = await db.execute(select(func.count(Case.id)).where(Case.product_id == product.id))
        total_product = prod_cases_result.scalar() or 0
        if total_product == 0:
            continue

        # Get all PT codes for this product's cases
        codings_result = await db.execute(
            select(CaseCoding.pt_code, func.count(CaseCoding.id).label("cnt"))
            .join(Case, Case.id == CaseCoding.case_id)
            .where(Case.product_id == product.id)
            .where(CaseCoding.pt_code.isnot(None))
            .group_by(CaseCoding.pt_code)
        )
        pt_counts = codings_result.all()

        total_other = max(total_all - total_product, 1)

        for row in pt_counts:
            pt_code = row[0]
            a = row[1]  # cases with this product + this AE

            # Estimate b: cases with AE in other products (simplified: total AE cases - a)
            all_ae_result = await db.execute(
                select(func.count(CaseCoding.id)).where(CaseCoding.pt_code == pt_code)
            )
            total_ae = all_ae_result.scalar() or 0
            b = max(total_ae - a, 1)

            n1 = total_product
            n2 = max(total_other, 1)

            prr = compute_prr(a, n1, b, n2)
            c = max(n1 - a, 1)
            d = max(n2 - b, 1)
            ror_data = compute_ror(a, b, c, d)

            chi_sq = 0.0
            if a > 0 and n1 > 0:
                expected = n1 * (b / n2)
                if expected > 0:
                    chi_sq = ((a - expected) ** 2) / expected

            threshold = "yes" if (prr >= 2.0 and a >= 3 and chi_sq >= 4.0) else "no"

            # Upsert: update existing metric if present, create new otherwise
            existing_metric_result = await db.execute(
                select(SignalMetric).where(
                    SignalMetric.product_id == product.id,
                    SignalMetric.pt_code == pt_code,
                )
            )
            existing_metric = existing_metric_result.scalar_one_or_none()
            if existing_metric:
                existing_metric.case_count = a
                existing_metric.prr = prr
                existing_metric.ror = ror_data["ror"]
                existing_metric.ror_lower_ci = ror_data["lower_ci"]
                existing_metric.ror_upper_ci = ror_data["upper_ci"]
                existing_metric.threshold_met = threshold
                existing_metric.computed_at = datetime.now(timezone.utc)
            else:
                metric = SignalMetric(
                    id=str(uuid.uuid4()),
                    product_id=product.id,
                    pt_code=pt_code,
                    case_count=a,
                    prr=prr,
                    ror=ror_data["ror"],
                    ror_lower_ci=ror_data["lower_ci"],
                    ror_upper_ci=ror_data["upper_ci"],
                    threshold_met=threshold,
                    computed_at=datetime.now(timezone.utc),
                )
                db.add(metric)
            metrics_created += 1

            if threshold == "yes":
                # Get pt_text
                pt_text_result = await db.execute(
                    select(CaseCoding.pt_text).where(
                        CaseCoding.pt_code == pt_code,
                        CaseCoding.case_id.in_(
                            select(Case.id).where(Case.product_id == product.id)
                        ),
                    ).limit(1)
                )
                pt_text = pt_text_result.scalar() or pt_code

                # Check if any alert exists for this product+pt combination (any status)
                existing_alert_result = await db.execute(
                    select(SignalAlert).where(
                        SignalAlert.product_id == product.id,
                        SignalAlert.pt_code == pt_code,
                    )
                )
                existing_alert = existing_alert_result.scalar_one_or_none()
                if existing_alert:
                    # Update PRR/ROR/N on existing alert (preserve status)
                    existing_alert.prr = prr
                    existing_alert.ror = ror_data["ror"]
                    existing_alert.n = a
                else:
                    alert = SignalAlert(
                        id=str(uuid.uuid4()),
                        product_id=product.id,
                        pt_code=pt_code,
                        pt_text=pt_text,
                        first_detected=datetime.now(timezone.utc),
                        prr=prr,
                        ror=ror_data["ror"],
                        n=a,
                        status="open",
                        created_at=datetime.now(timezone.utc),
                    )
                    db.add(alert)
                    alerts_created += 1

    await db.commit()
    return {"metrics_computed": metrics_created, "alerts_created": alerts_created}


@router.get("/alerts", response_model=List[SignalAlertOut])
async def list_alerts(
    status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    q = select(SignalAlert).order_by(SignalAlert.created_at.desc())
    if status:
        q = q.where(SignalAlert.status == status)
    result = await db.execute(q)
    alerts = result.scalars().all()

    # Fetch product names in bulk
    product_ids = list({a.product_id for a in alerts})
    products_result = await db.execute(select(Product).where(Product.id.in_(product_ids)))
    product_map = {p.id: p.name for p in products_result.scalars().all()}

    # Build enriched output
    out = []
    for alert in alerts:
        d = {
            "id": alert.id,
            "product_id": alert.product_id,
            "product_name": product_map.get(alert.product_id),
            "pt_code": alert.pt_code,
            "pt_text": alert.pt_text,
            "first_detected": alert.first_detected,
            "prr": alert.prr,
            "ror": alert.ror,
            "n": alert.n,
            "status": alert.status,
            "created_at": alert.created_at,
        }
        out.append(d)
    return out


@router.get("/alerts/{alert_id}", response_model=SignalAlertOut)
async def get_alert(
    alert_id: str,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(SignalAlert).where(SignalAlert.id == alert_id))
    alert = result.scalar_one_or_none()
    if not alert:
        raise HTTPException(404, "Alert not found")
    prod_result = await db.execute(select(Product).where(Product.id == alert.product_id))
    product = prod_result.scalar_one_or_none()
    return {
        "id": alert.id,
        "product_id": alert.product_id,
        "product_name": product.name if product else None,
        "pt_code": alert.pt_code,
        "pt_text": alert.pt_text,
        "first_detected": alert.first_detected,
        "prr": alert.prr,
        "ror": alert.ror,
        "n": alert.n,
        "status": alert.status,
        "created_at": alert.created_at,
    }


@router.patch("/alerts/{alert_id}/status", response_model=SignalAlertOut)
async def update_alert_status(
    alert_id: str,
    req: AlertStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in STAFF_ROLES:
        raise HTTPException(403, "Insufficient permissions")
    result = await db.execute(select(SignalAlert).where(SignalAlert.id == alert_id))
    alert = result.scalar_one_or_none()
    if not alert:
        raise HTTPException(404, "Alert not found")
    alert.status = req.status
    await db.commit()
    await db.refresh(alert)
    return alert


@router.get("/metrics", response_model=List[SignalMetricOut])
async def list_metrics(
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(SignalMetric).order_by(SignalMetric.computed_at.desc()))
    return result.scalars().all()
