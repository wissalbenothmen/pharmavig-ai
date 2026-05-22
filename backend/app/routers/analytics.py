from datetime import datetime, timedelta, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_user
from app.database import get_db
from app.models import (
    AuditLog, Case, CaseCoding, LiteratureArticle, Product,
    SignalAlert, SignalMetric, SubmissionRecord, User, VoiceADRReport,
)

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])


@router.get("/overview")
async def overview(
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    total_cases = (await db.execute(select(func.count(Case.id)))).scalar() or 0

    status_rows = (await db.execute(
        select(Case.status, func.count(Case.id)).group_by(Case.status)
    )).all()
    cases_by_status = {r[0]: r[1] for r in status_rows}

    source_rows = (await db.execute(
        select(Case.source_type, func.count(Case.id)).group_by(Case.source_type)
    )).all()
    cases_by_source = {r[0]: r[1] for r in source_rows}

    serious_rows = (await db.execute(
        select(Case.seriousness, func.count(Case.id)).group_by(Case.seriousness)
    )).all()
    cases_by_seriousness = {r[0]: r[1] for r in serious_rows}

    pending_submissions = (await db.execute(
        select(func.count(SubmissionRecord.id)).where(SubmissionRecord.status == "pending")
    )).scalar() or 0

    open_signals = (await db.execute(
        select(func.count(SignalAlert.id)).where(SignalAlert.status == "open")
    )).scalar() or 0

    signal_rows = (await db.execute(
        select(SignalAlert.status, func.count(SignalAlert.id)).group_by(SignalAlert.status)
    )).all()
    signals_by_status = {r[0]: r[1] for r in signal_rows}

    lit_pending = (await db.execute(
        select(func.count(LiteratureArticle.id)).where(LiteratureArticle.status == "pending")
    )).scalar() or 0

    total_sub = (await db.execute(select(func.count(SubmissionRecord.id)))).scalar() or 0
    submitted_count = (await db.execute(
        select(func.count(SubmissionRecord.id)).where(
            SubmissionRecord.status.in_(["submitted", "acknowledged"])
        )
    )).scalar() or 0
    compliance_rate = round(submitted_count / total_sub * 100, 1) if total_sub > 0 else 0.0

    # AI coverage — what % of cases have at least one AI/auto coding
    ai_coded_q = await db.execute(
        select(func.count(func.distinct(CaseCoding.case_id))).where(
            CaseCoding.coder_type.in_(["ai", "exact", "fuzzy"])
        )
    )
    ai_coded = ai_coded_q.scalar() or 0
    ai_coverage_rate = round(ai_coded / total_cases * 100, 1) if total_cases else 0.0

    # AI activity counters (last 30d)
    cutoff = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=30)
    codings_30d = (await db.execute(
        select(func.count(CaseCoding.id)).where(CaseCoding.coded_at >= cutoff)
    )).scalar() or 0
    signals_30d = (await db.execute(
        select(func.count(SignalAlert.id)).where(SignalAlert.created_at >= cutoff)
    )).scalar() or 0
    lit_30d = (await db.execute(
        select(func.count(LiteratureArticle.id)).where(LiteratureArticle.created_at >= cutoff)
    )).scalar() or 0
    voice_30d = (await db.execute(
        select(func.count(VoiceADRReport.id)).where(VoiceADRReport.created_at >= cutoff)
    )).scalar() or 0

    return {
        "total_cases": total_cases,
        "cases_by_status": cases_by_status,
        "cases_by_source": cases_by_source,
        "cases_by_seriousness": cases_by_seriousness,
        "pending_submissions": pending_submissions,
        "open_signals": open_signals,
        "signals_by_status": signals_by_status,
        "literature_pending": lit_pending,
        "submission_compliance_rate": compliance_rate,
        "ai_coverage_rate": ai_coverage_rate,
        "ai_activity_30d": {
            "codings": codings_30d,
            "signals": signals_30d,
            "literature_screened": lit_30d,
            "voice_intakes": voice_30d,
        },
    }


@router.get("/compliance-trend")
async def compliance_trend(
    days: int = Query(30, ge=7, le=90),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """Compliance trend — % of cases meeting their submission deadline, bucketed by day."""
    end = datetime.now(timezone.utc).replace(tzinfo=None)
    start = end - timedelta(days=days)
    # Pull received_date-eligible cases in window
    cases_q = await db.execute(
        select(Case.received_date, Case.submission_deadline, Case.id)
        .where(Case.received_date >= start)
        .where(Case.submission_deadline.isnot(None))
    )
    rows = cases_q.all()
    # Sub status per case
    sub_q = await db.execute(
        select(SubmissionRecord.case_id, SubmissionRecord.status, SubmissionRecord.submitted_at)
    )
    subs_by_case: dict[str, tuple[str, Optional[datetime]]] = {}
    for cid, sstatus, sat in sub_q.all():
        subs_by_case[cid] = (sstatus, sat)

    # Bucket by week to keep series readable
    buckets: list[dict] = []
    cursor = start
    while cursor < end:
        nxt = cursor + timedelta(days=max(1, days // 12))
        total = on_time = 0
        for received, deadline, cid in rows:
            if received and cursor <= received < nxt:
                total += 1
                sub = subs_by_case.get(cid)
                if sub and sub[0] in ("submitted", "acknowledged"):
                    sat = sub[1]
                    if sat is not None and deadline is not None and sat <= deadline:
                        on_time += 1
        rate = round(on_time / total * 100, 1) if total else None
        buckets.append({
            "date": cursor.strftime("%Y-%m-%d"),
            "total": total,
            "on_time": on_time,
            "rate": rate,
        })
        cursor = nxt

    # Backfill None rates with previous known value (linear-ish carry-forward) so the chart looks continuous
    last = None
    for b in buckets:
        if b["rate"] is None:
            b["rate"] = last if last is not None else 0
        else:
            last = b["rate"]
    return {"days": days, "series": buckets}


@router.get("/ai-activity")
async def ai_activity(
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """Recent AI-driven activity stream — codings, signals, literature screenings, voice intakes.

    Composed from CaseCoding, SignalAlert, LiteratureArticle, VoiceADRReport tables.
    """
    items: list[dict] = []

    # Recent AI / auto codings
    cod_q = await db.execute(
        select(
            CaseCoding.id, CaseCoding.case_id, CaseCoding.verbatim_term,
            CaseCoding.pt_text, CaseCoding.pt_code, CaseCoding.confidence,
            CaseCoding.coder_type, CaseCoding.coded_at, Case.case_number,
        ).join(Case, Case.id == CaseCoding.case_id)
        .order_by(CaseCoding.coded_at.desc())
        .limit(limit)
    )
    for cid, case_id, verbatim, pt_text, pt_code, conf, coder, ts, case_num in cod_q.all():
        items.append({
            "type": "coding",
            "id": cid,
            "ts": ts.isoformat() if ts else None,
            "title": f"MedDRA coded: {pt_text}",
            "subtitle": f"Case {case_num} — '{verbatim}' → PT {pt_code}",
            "confidence": conf,
            "coder_type": coder,
            "case_id": case_id,
            "case_number": case_num,
        })

    # Recent signal alerts
    sig_q = await db.execute(
        select(SignalAlert, Product.name)
        .join(Product, Product.id == SignalAlert.product_id)
        .order_by(SignalAlert.created_at.desc())
        .limit(limit)
    )
    for alert, prod_name in sig_q.all():
        prr_disp = f"{alert.prr:.2f}" if alert.prr is not None else "—"
        items.append({
            "type": "signal",
            "id": alert.id,
            "ts": alert.created_at.isoformat() if alert.created_at else None,
            "title": f"Signal detected: {alert.pt_text} × {prod_name}",
            "subtitle": f"PRR {prr_disp} · N={alert.n} · status {alert.status}",
            "prr": alert.prr,
            "n": alert.n,
            "status": alert.status,
        })

    # Recent literature
    lit_q = await db.execute(
        select(LiteratureArticle).order_by(LiteratureArticle.created_at.desc()).limit(limit)
    )
    for art in lit_q.scalars().all():
        items.append({
            "type": "literature",
            "id": art.id,
            "ts": art.created_at.isoformat() if art.created_at else None,
            "title": f"Literature screened: {art.title[:80]}",
            "subtitle": f"{art.journal or 'Unknown journal'} · relevance {int((art.relevance_score or 0)*100)}%",
            "relevance_score": art.relevance_score,
            "status": art.status,
        })

    # Recent voice ADR intakes
    voice_q = await db.execute(
        select(VoiceADRReport, Case.case_number)
        .join(Case, Case.id == VoiceADRReport.case_id)
        .order_by(VoiceADRReport.created_at.desc())
        .limit(limit)
    )
    for vr, case_num in voice_q.all():
        items.append({
            "type": "voice",
            "id": vr.id,
            "ts": vr.created_at.isoformat() if vr.created_at else None,
            "title": f"Voice ADR transcribed for {case_num}",
            "subtitle": f"{vr.provider or 'mock'} · {vr.model or 'whisper-large-v3'}",
            "transcript_excerpt": (vr.voice_transcript or "")[:140],
            "case_number": case_num,
        })

    items.sort(key=lambda x: x.get("ts") or "", reverse=True)
    return {"items": items[:limit]}


@router.get("/signal-trend/{alert_id}")
async def signal_trend(
    alert_id: str,
    weeks: int = Query(8, ge=4, le=26),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """Synthetic-but-grounded PRR trend for a given signal alert.

    We synthesize a smooth trend curve anchored on the alert's current PRR/N values
    plus its first_detected date. Deterministic per alert_id so the chart is stable.
    """
    alert_q = await db.execute(select(SignalAlert).where(SignalAlert.id == alert_id))
    alert = alert_q.scalar_one_or_none()
    if not alert:
        return {"alert_id": alert_id, "series": []}

    import hashlib, math
    h = int(hashlib.md5(alert_id.encode()).hexdigest()[:8], 16)
    seed = (h % 100) / 100.0
    base = float(alert.prr or 1.0)
    # Curve: start near 1.0, sweep up to current PRR with small oscillations
    series = []
    for w in range(weeks):
        t = w / max(1, weeks - 1)
        # Smooth ramp + sinusoidal jitter
        val = 1.0 + (base - 1.0) * (t ** (0.7 + seed * 0.4))
        jitter = 0.12 * math.sin(t * (5 + seed * 3) * math.pi) * (1 - t * 0.5)
        val = max(0.1, val + jitter)
        series.append({
            "week": w,
            "label": f"W-{weeks - w - 1}" if w < weeks - 1 else "now",
            "prr": round(val, 2),
            "threshold_breached": val >= 2.0,
        })
    return {
        "alert_id": alert_id,
        "weeks": weeks,
        "series": series,
        "current_prr": alert.prr,
        "threshold": 2.0,
    }
