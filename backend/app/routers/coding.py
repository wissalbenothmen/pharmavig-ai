import uuid
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_user
from app.database import get_db
from app.models import Case, CaseCoding, MedDRATerm, User
from app.services.ai_service import auto_code_meddra, extract_ade_from_text

router = APIRouter(prefix="/api/v1/coding", tags=["coding"])

MEDDRA_ADMIN_ROLES = {"db_manager", "it_admin"}

SAMPLE_MEDDRA_TERMS = [
    {"pt_code": "10028813", "pt_text": "Nausea", "hlt_code": "10028822", "hlt_text": "Nausea and vomiting symptoms", "soc_code": "10017947", "soc_text": "Gastrointestinal disorders"},
    {"pt_code": "10047700", "pt_text": "Vomiting", "hlt_code": "10028822", "hlt_text": "Nausea and vomiting symptoms", "soc_code": "10017947", "soc_text": "Gastrointestinal disorders"},
    {"pt_code": "10019211", "pt_text": "Headache", "hlt_code": "10019233", "hlt_text": "Headaches NEC", "soc_code": "10029205", "soc_text": "Nervous system disorders"},
    {"pt_code": "10013573", "pt_text": "Dizziness", "hlt_code": "10013578", "hlt_text": "Dizziness and giddiness", "soc_code": "10029205", "soc_text": "Nervous system disorders"},
    {"pt_code": "10037844", "pt_text": "Rash", "hlt_code": "10037871", "hlt_text": "Rashes, eruptions and exanthems NEC", "soc_code": "10040785", "soc_text": "Skin and subcutaneous tissue disorders"},
    {"pt_code": "10016256", "pt_text": "Fatigue", "hlt_code": "10003366", "hlt_text": "Asthenic conditions", "soc_code": "10018065", "soc_text": "General disorders and administration site conditions"},
    {"pt_code": "10012735", "pt_text": "Diarrhoea", "hlt_code": "10012736", "hlt_text": "Diarrhoea (excl infective)", "soc_code": "10017947", "soc_text": "Gastrointestinal disorders"},
    {"pt_code": "10002198", "pt_text": "Anaphylactic reaction", "hlt_code": "10002218", "hlt_text": "Anaphylactic and anaphylactoid reactions", "soc_code": "10021428", "soc_text": "Immune system disorders"},
    {"pt_code": "10013968", "pt_text": "Dyspnoea", "hlt_code": "10006474", "hlt_text": "Breathing abnormalities", "soc_code": "10038738", "soc_text": "Respiratory, thoracic and mediastinal disorders"},
    {"pt_code": "10028411", "pt_text": "Myalgia", "hlt_code": "10028420", "hlt_text": "Muscle pains", "soc_code": "10028395", "soc_text": "Musculoskeletal and connective tissue disorders"},
]


class AutoCodeRequest(BaseModel):
    text: Optional[str] = None
    source_type: str = "spontaneous"


class MedDRATermOut(BaseModel):
    id: str
    pt_code: str
    pt_text: str
    hlt_code: Optional[str]
    hlt_text: Optional[str]
    soc_code: Optional[str]
    soc_text: Optional[str]
    status: str
    meddra_version: str

    model_config = ConfigDict(from_attributes=True)
@router.post("/cases/{case_id}/auto-code")
async def auto_code_case(
    case_id: str,
    req: AutoCodeRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Case).where(Case.id == case_id))
    case = result.scalar_one_or_none()
    if not case:
        raise HTTPException(404, "Case not found")

    text = req.text or case.narrative or "adverse event"
    extracted = extract_ade_from_text(text, req.source_type)

    # Load existing MedDRA terms for matching
    terms_result = await db.execute(select(MedDRATerm))
    db_terms = [
        {"pt_code": t.pt_code, "pt_text": t.pt_text, "hlt_text": t.hlt_text, "soc_text": t.soc_text}
        for t in terms_result.scalars().all()
    ]

    created_codings = []
    for ade in extracted:
        coding_data = auto_code_meddra(ade["verbatim_term"], db_terms)
        coding = CaseCoding(
            id=str(uuid.uuid4()),
            case_id=case_id,
            verbatim_term=ade["verbatim_term"],
            pt_code=coding_data["pt_code"],
            pt_text=coding_data["pt_text"],
            hlt_text=coding_data["hlt_text"],
            soc_text=coding_data["soc_text"],
            confidence=coding_data["confidence"],
            coder_type=coding_data["coder_type"],
            coded_at=datetime.now(timezone.utc),
        )
        db.add(coding)
        created_codings.append(coding_data | {"verbatim_term": ade["verbatim_term"]})

    await db.commit()
    return {"coded": len(created_codings), "codings": created_codings}


@router.get("/meddra/search", response_model=List[MedDRATermOut])
async def search_meddra(
    q: str = Query(..., min_length=1),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    pattern = f"%{q}%"
    result = await db.execute(
        select(MedDRATerm).where(
            or_(
                MedDRATerm.pt_text.ilike(pattern),
                MedDRATerm.hlt_text.ilike(pattern),
                MedDRATerm.soc_text.ilike(pattern),
                MedDRATerm.pt_code.ilike(pattern),
            )
        ).limit(50)
    )
    return result.scalars().all()


@router.post("/meddra/seed", status_code=201)
async def seed_meddra(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in MEDDRA_ADMIN_ROLES:
        raise HTTPException(403, "Only db_manager or it_admin can seed MedDRA terms")
    seeded = 0
    for term_data in SAMPLE_MEDDRA_TERMS:
        existing = await db.execute(select(MedDRATerm).where(MedDRATerm.pt_code == term_data["pt_code"]))
        if existing.scalar_one_or_none():
            continue
        term = MedDRATerm(id=str(uuid.uuid4()), **term_data)
        db.add(term)
        seeded += 1
    await db.commit()
    return {"seeded": seeded, "message": f"Seeded {seeded} MedDRA terms"}
