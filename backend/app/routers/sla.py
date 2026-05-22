"""
SLA Monitoring Router — FDA deadline compliance dashboard.
"""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_user
from app.database import get_db
from app.models import Case, User
from app.services.sla_monitor import get_cases_needing_attention, get_deadline_status

router = APIRouter(prefix="/api/v1/sla", tags=["SLA Monitoring"])


@router.get("/dashboard")
async def sla_dashboard(
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    """Returns cases categorized by FDA reporting deadline urgency."""
    result = await db.execute(
        select(Case).where(Case.status.in_(["new", "in_review"]))
    )
    cases = result.scalars().all()
    cases_as_dicts = [
        {
            "id": c.id,
            "case_number": c.case_number,
            "submission_deadline": c.submission_deadline,
            "seriousness": c.seriousness,
            "reporting_category": c.reporting_category,
            "status": c.status,
        }
        for c in cases
    ]
    attention = get_cases_needing_attention(cases_as_dicts)
    return {
        "total_open_cases": len(cases_as_dicts),
        "overdue_count": len(attention["overdue"]),
        "critical_count": len(attention["critical"]),
        "warning_count": len(attention["warning"]),
        "overdue": attention["overdue"],
        "critical": attention["critical"],
        "warning": attention["warning"],
        "fda_requirement": "Serious unexpected ADEs must be reported within 15 calendar days",
    }


@router.get("/cases/{case_id}/deadline")
async def case_deadline_status(
    case_id: str,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    result = await db.execute(select(Case).where(Case.id == case_id))
    case = result.scalar_one_or_none()
    if not case:
        from fastapi import HTTPException
        raise HTTPException(404, "Case not found")
    return get_deadline_status(case.submission_deadline)
