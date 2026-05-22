import uuid
from datetime import datetime, timedelta, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_user
from app.database import get_db
from app.models import Case, SubmissionRecord, User

router = APIRouter(prefix="/api/v1/submissions", tags=["submissions"])

SUBMISSION_STAFF_ROLES = {"pv_officer", "safety_scientist", "regulatory_affairs", "qppv", "db_manager", "it_admin"}
VALID_SUBMISSION_STATUSES = {"pending", "submitted", "acknowledged", "failed"}


class SubmissionCreate(BaseModel):
    case_id: str
    submission_type: str = "e2b_xml"
    jurisdiction: str = "FDA"
    deadline: Optional[datetime] = None


class SubmissionStatusUpdate(BaseModel):
    status: str
    submitted_at: Optional[datetime] = None


class SubmissionOut(BaseModel):
    id: str
    case_id: str
    submission_type: str
    jurisdiction: str
    submitted_at: Optional[datetime]
    status: str
    deadline: Optional[datetime]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
@router.get("/", response_model=List[SubmissionOut])
async def list_submissions(
    status: Optional[str] = Query(None),
    jurisdiction: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    q = select(SubmissionRecord).order_by(SubmissionRecord.created_at.desc())
    if status:
        q = q.where(SubmissionRecord.status == status)
    if jurisdiction:
        q = q.where(SubmissionRecord.jurisdiction == jurisdiction)
    result = await db.execute(q)
    return result.scalars().all()


@router.post("/", response_model=SubmissionOut, status_code=201)
async def create_submission(
    req: SubmissionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    case_result = await db.execute(select(Case).where(Case.id == req.case_id))
    case = case_result.scalar_one_or_none()
    if not case:
        raise HTTPException(404, "Case not found")

    deadline = req.deadline or case.submission_deadline
    sub = SubmissionRecord(
        id=str(uuid.uuid4()),
        case_id=req.case_id,
        submission_type=req.submission_type,
        jurisdiction=req.jurisdiction,
        status="pending",
        deadline=deadline,
        created_at=datetime.now(timezone.utc),
    )
    db.add(sub)
    await db.commit()
    await db.refresh(sub)
    return sub


@router.patch("/{submission_id}/status", response_model=SubmissionOut)
async def update_submission_status(
    submission_id: str,
    req: SubmissionStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in SUBMISSION_STAFF_ROLES:
        raise HTTPException(403, "Insufficient permissions")
    if req.status not in VALID_SUBMISSION_STATUSES:
        raise HTTPException(400, f"Invalid status. Must be one of: {', '.join(sorted(VALID_SUBMISSION_STATUSES))}")
    result = await db.execute(select(SubmissionRecord).where(SubmissionRecord.id == submission_id))
    sub = result.scalar_one_or_none()
    if not sub:
        raise HTTPException(404, "Submission not found")
    sub.status = req.status
    if req.submitted_at:
        sub.submitted_at = req.submitted_at
    elif req.status == "submitted":
        sub.submitted_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(sub)
    return sub


@router.get("/deadlines")
async def get_deadlines(
    days: int = Query(7, ge=1),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    cutoff = datetime.now(timezone.utc) + timedelta(days=days)
    result = await db.execute(
        select(Case)
        .where(Case.submission_deadline <= cutoff)
        .where(Case.status.in_(["new", "in_review"]))
        .order_by(Case.submission_deadline.asc())
    )
    cases = result.scalars().all()
    return [
        {
            "case_id": c.id,
            "case_number": c.case_number,
            "deadline": c.submission_deadline,
            "status": c.status,
            "seriousness": c.seriousness,
        }
        for c in cases
    ]
