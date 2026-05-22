import uuid
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_user
from app.database import get_db
from app.models import LiteratureArticle, User

router = APIRouter(prefix="/api/v1/literature", tags=["literature"])


class ArticleCreate(BaseModel):
    pmid: str
    title: str
    abstract: Optional[str] = None
    journal: Optional[str] = None
    publication_date: Optional[datetime] = None
    relevance_score: Optional[float] = None


class ArticleOut(BaseModel):
    id: str
    pmid: str
    title: str
    abstract: Optional[str]
    journal: Optional[str]
    publication_date: Optional[datetime]
    relevance_score: Optional[float]
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
@router.get("/", response_model=List[ArticleOut])
async def list_articles(
    status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    q = select(LiteratureArticle).order_by(LiteratureArticle.created_at.desc())
    if status:
        q = q.where(LiteratureArticle.status == status)
    result = await db.execute(q)
    return result.scalars().all()


@router.post("/", response_model=ArticleOut, status_code=201)
async def create_article(
    req: ArticleCreate,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    existing = await db.execute(select(LiteratureArticle).where(LiteratureArticle.pmid == req.pmid))
    if existing.scalar_one_or_none():
        raise HTTPException(400, "Article with this PMID already exists")
    article = LiteratureArticle(
        id=str(uuid.uuid4()),
        status="pending",
        created_at=datetime.now(timezone.utc),
        **req.model_dump(),
    )
    db.add(article)
    await db.commit()
    await db.refresh(article)
    return article


@router.patch("/{article_id}/status", response_model=ArticleOut)
async def update_article_status(
    article_id: str,
    status: str = Query(...),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(LiteratureArticle).where(LiteratureArticle.id == article_id))
    article = result.scalar_one_or_none()
    if not article:
        raise HTTPException(404, "Article not found")
    article.status = status
    await db.commit()
    await db.refresh(article)
    return article


@router.post("/{article_id}/mark-icsr-created", response_model=ArticleOut)
async def mark_icsr_created(
    article_id: str,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(LiteratureArticle).where(LiteratureArticle.id == article_id))
    article = result.scalar_one_or_none()
    if not article:
        raise HTTPException(404, "Article not found")
    article.status = "icsr_created"
    await db.commit()
    await db.refresh(article)
    return article
