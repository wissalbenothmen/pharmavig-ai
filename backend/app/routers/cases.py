import os, tempfile, uuid
from datetime import datetime, timedelta, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from fastapi.responses import Response
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.auth import get_current_user
from app.database import get_db
from app.models import (
    AuditLog, Case, CaseCoding, User, Product, SignalMetric, VoiceADRReport,
)
from app.services.whisper_service import WhisperService
from app.services.adr_signal_analyzer import ADRSignalAnalyzer
from app.services.case_brief_pdf_service import render_case_brief_pdf, safe_pdf_filename

router = APIRouter(prefix="/api/v1/cases", tags=["cases"])

_ALLOWED_AUDIO_EXT = {".wav", ".mp3", ".m4a", ".mp4", ".webm", ".ogg", ".flac"}


def _validate_audio_filename(filename: str) -> str:
    if not filename:
        raise HTTPException(status_code=400, detail="Missing filename")
    ext = os.path.splitext(filename)[1].lower()
    if ext not in _ALLOWED_AUDIO_EXT:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported audio type {ext!r}. Allowed: {sorted(_ALLOWED_AUDIO_EXT)}",
        )
    return ext


VALID_STATUSES = {"new", "in_review", "submitted", "closed"}

_REPORTING_DAYS = {
    "expedited_7day": 7,
    "expedited_15day": 15,
    "periodic": 90,
}


def _compute_deadline(seriousness: str, reporting_category: str, received_date: datetime) -> Optional[datetime]:
    days = _REPORTING_DAYS.get(reporting_category)
    if days is None:
        return None
    return received_date + timedelta(days=days)


class CaseCreate(BaseModel):
    product_id: str
    source_type: str  # spontaneous|literature|social_media|ehr|clinical_trial
    received_date: Optional[datetime] = None
    seriousness: str = "non_serious"
    expectedness: str = "unexpected"
    reporting_category: str = "periodic"
    narrative: Optional[str] = None


class CaseStatusUpdate(BaseModel):
    status: str
    reason: Optional[str] = None


class CodingCreate(BaseModel):
    verbatim_term: str
    pt_code: Optional[str] = None
    pt_text: Optional[str] = None
    hlt_text: Optional[str] = None
    soc_text: Optional[str] = None
    confidence: Optional[float] = None
    coder_type: str = "ai"


class CodingOut(BaseModel):
    id: str
    case_id: str
    verbatim_term: str
    pt_code: Optional[str]
    pt_text: Optional[str]
    hlt_text: Optional[str]
    soc_text: Optional[str]
    confidence: Optional[float]
    coder_type: str
    coded_at: datetime

    model_config = ConfigDict(from_attributes=True)
class CaseOut(BaseModel):
    id: str
    case_number: str
    product_id: str
    source_type: str
    received_date: datetime
    seriousness: str
    expectedness: str
    reporting_category: str
    submission_deadline: Optional[datetime]
    narrative: Optional[str]
    status: str
    created_by: str
    created_at: datetime
    updated_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)
def _next_case_number() -> str:
    ts = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    return f"PV-{ts}-{str(uuid.uuid4())[:6].upper()}"


@router.get("/", response_model=List[CaseOut])
async def list_cases(
    status: Optional[str] = Query(None),
    source_type: Optional[str] = Query(None),
    seriousness: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    q = select(Case).order_by(Case.created_at.desc())
    if status:
        q = q.where(Case.status == status)
    if source_type:
        q = q.where(Case.source_type == source_type)
    if seriousness:
        q = q.where(Case.seriousness == seriousness)
    result = await db.execute(q)
    return result.scalars().all()


@router.post("/", response_model=CaseOut, status_code=201)
async def create_case(
    req: CaseCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    received = req.received_date or datetime.now(timezone.utc)
    deadline = _compute_deadline(req.seriousness, req.reporting_category, received)
    case = Case(
        id=str(uuid.uuid4()),
        case_number=_next_case_number(),
        product_id=req.product_id,
        source_type=req.source_type,
        received_date=received,
        seriousness=req.seriousness,
        expectedness=req.expectedness,
        reporting_category=req.reporting_category,
        submission_deadline=deadline,
        narrative=req.narrative,
        status="new",
        created_by=current_user.id,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    db.add(case)
    log = AuditLog(
        actor_id=current_user.id,
        action="CREATE_CASE",
        entity_type="case",
        entity_id=case.id,
        new_value=f"case_number={case.case_number}",
        created_at=datetime.now(timezone.utc),
    )
    db.add(log)
    await db.commit()
    await db.refresh(case)
    return case


@router.get("/{case_id}", response_model=CaseOut)
async def get_case(
    case_id: str,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Case).where(Case.id == case_id))
    c = result.scalar_one_or_none()
    if not c:
        raise HTTPException(404, "Case not found")
    return c


@router.patch("/{case_id}/status", response_model=CaseOut)
async def update_case_status(
    case_id: str,
    req: CaseStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if req.status not in VALID_STATUSES:
        raise HTTPException(400, f"Invalid status. Must be one of: {', '.join(sorted(VALID_STATUSES))}")
    result = await db.execute(select(Case).where(Case.id == case_id))
    c = result.scalar_one_or_none()
    if not c:
        raise HTTPException(404, "Case not found")
    old_status = c.status
    c.status = req.status
    c.updated_at = datetime.now(timezone.utc)
    log = AuditLog(
        actor_id=current_user.id,
        action="UPDATE_STATUS",
        entity_type="case",
        entity_id=case_id,
        old_value=old_status,
        new_value=req.status,
        reason_for_change=req.reason,
        created_at=datetime.now(timezone.utc),
    )
    db.add(log)
    await db.commit()
    await db.refresh(c)
    return c


@router.get("/{case_id}/codings", response_model=List[CodingOut])
async def get_codings(
    case_id: str,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(CaseCoding).where(CaseCoding.case_id == case_id))
    return result.scalars().all()


@router.post("/{case_id}/codings", response_model=CodingOut, status_code=201)
async def add_coding(
    case_id: str,
    req: CodingCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Case).where(Case.id == case_id))
    c = result.scalar_one_or_none()
    if not c:
        raise HTTPException(404, "Case not found")
    coding = CaseCoding(
        id=str(uuid.uuid4()),
        case_id=case_id,
        coded_at=datetime.now(timezone.utc),
        **req.model_dump(),
    )
    db.add(coding)
    await db.commit()
    await db.refresh(coding)
    return coding


@router.get("/{case_id}/timeline")
async def get_timeline(
    case_id: str,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(AuditLog)
        .where(AuditLog.entity_type == "case", AuditLog.entity_id == case_id)
        .order_by(AuditLog.created_at.asc())
    )
    logs = result.scalars().all()
    return [
        {
            "id": l.id,
            "actor_id": l.actor_id,
            "action": l.action,
            "old_value": l.old_value,
            "new_value": l.new_value,
            "reason": l.reason_for_change,
            "created_at": l.created_at,
        }
        for l in logs
    ]


# ===== Phase A — voice ADR intake =====

@router.post("/{case_id}/voice-adr", status_code=201)
async def upload_voice_adr(
    case_id: str,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Phase A — audio → Whisper Large v3 → VoiceADRReport tied to the case."""
    c_q = await db.execute(select(Case).where(Case.id == case_id))
    case = c_q.scalar_one_or_none()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    ext = _validate_audio_filename(file.filename or "")
    audio_bytes = await file.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Empty audio file")

    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        whisper = WhisperService()
        result = await whisper.transcribe_audio(tmp_path)
    finally:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass

    if "error" in result:
        raise HTTPException(status_code=502, detail=result["error"])

    transcript = result.get("transcript", "") or ""
    report = VoiceADRReport(
        case_id=case_id,
        reporter_id=current_user.id,
        voice_file_url=f"blob://pharmavigai-adr/{file.filename}",
        voice_transcript=transcript,
        transcript_status="completed" if transcript else "failed",
        provider=result.get("provider"),
        model=result.get("model"),
    )
    db.add(report)
    await db.commit()
    await db.refresh(report)
    return {
        "id": report.id,
        "case_id": report.case_id,
        "transcript": report.voice_transcript,
        "provider": report.provider,
        "model": report.model,
    }


# ===== Phase B + C — voice ADR ↔ MedDRA coding + signal metrics =====

async def _gather_signal_audit(case_id: str, db: AsyncSession):
    c_q = await db.execute(select(Case).where(Case.id == case_id))
    case = c_q.scalar_one_or_none()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    vr_q = await db.execute(
        select(VoiceADRReport)
        .where(VoiceADRReport.case_id == case_id)
        .order_by(VoiceADRReport.created_at.desc())
    )
    latest = vr_q.scalars().first()
    transcript = (latest.voice_transcript if latest else "") or ""

    cc_q = await db.execute(select(CaseCoding).where(CaseCoding.case_id == case_id))
    codings = cc_q.scalars().all()
    coding_dicts = [
        {
            "id": c.id, "verbatim_term": c.verbatim_term,
            "pt_code": c.pt_code, "pt_text": c.pt_text,
            "soc_text": c.soc_text, "confidence": c.confidence,
        }
        for c in codings
    ]

    sm_q = await db.execute(select(SignalMetric).where(SignalMetric.product_id == case.product_id))
    metrics = sm_q.scalars().all()
    metric_dicts = [
        {
            "pt_code": s.pt_code, "case_count": s.case_count,
            "prr": s.prr, "ror": s.ror, "threshold_met": s.threshold_met,
        }
        for s in metrics
    ]

    p_q = await db.execute(select(Product).where(Product.id == case.product_id))
    product = p_q.scalar_one_or_none()
    product_dict = (
        {"id": product.id, "name": getattr(product, "product_name", None) or getattr(product, "name", None)}
        if product else None
    )

    case_dict = {
        "id": case.id, "case_number": case.case_number,
        "source_type": case.source_type, "seriousness": case.seriousness,
        "expectedness": case.expectedness, "reporting_category": case.reporting_category,
        "narrative": case.narrative, "status": case.status,
    }

    analyzer = ADRSignalAnalyzer()
    result = await analyzer.analyze(transcript, case_dict, coding_dicts, metric_dicts)
    return case, case_dict, product_dict, transcript, coding_dicts, metric_dicts, result


@router.post("/{case_id}/voice-signal-audit")
async def voice_signal_audit(
    case_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Phase B — cross-validate voice ADR against case codings + signal metrics."""
    case, case_dict, product, transcript, codings, metrics, result = await _gather_signal_audit(case_id, db)
    return {
        "status": "completed" if transcript else "no_transcript",
        "mode": result.get("mode"),
        "case_id": case_id,
        "transcript_excerpt": (transcript or "")[:500],
        "codings_checked": len(codings),
        "signal_metrics_checked": len(metrics),
        "voice_pts": result.get("voice_pts", []),
        "missing_in_coding": result.get("missing_in_coding", []),
        "seriousness_markers": result.get("seriousness_markers", {}),
        "inferred_voice_seriousness": result.get("inferred_voice_seriousness"),
        "seriousness_drift": result.get("seriousness_drift"),
        "signals_of_concern": result.get("signals_of_concern", []),
        "talking_points": result.get("talking_points", []),
    }


@router.get("/{case_id}/case-brief.pdf")
async def case_brief_pdf(
    case_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Phase C — render the pharmacovigilance case brief PDF."""
    case, case_dict, product, transcript, codings, metrics, result = await _gather_signal_audit(case_id, db)
    pdf_bytes = render_case_brief_pdf(
        case=case_dict,
        product=product,
        transcript=transcript or None,
        voice_pts=result.get("voice_pts", []),
        missing_in_coding=result.get("missing_in_coding", []),
        seriousness_markers=result.get("seriousness_markers", {}),
        inferred_voice_seriousness=result.get("inferred_voice_seriousness", "unspecified"),
        seriousness_drift=result.get("seriousness_drift"),
        signals_of_concern=result.get("signals_of_concern", []),
        talking_points=result.get("talking_points", []),
        generated_by=getattr(current_user, "email", None) or str(current_user.id),
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{safe_pdf_filename(case.case_number)}"',
            "X-PharmaVigAI-MissingPT": str(len(result.get("missing_in_coding", []))),
            "X-PharmaVigAI-SignalsOfConcern": str(len(result.get("signals_of_concern", []))),
            "X-PharmaVigAI-Drift": "true" if result.get("seriousness_drift") else "false",
            "X-PharmaVigAI-Mode": result.get("mode", "unknown"),
        },
    )
