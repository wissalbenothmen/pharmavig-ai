import uuid
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_user
from app.database import get_db
from app.models import Product, User

router = APIRouter(prefix="/api/v1/products", tags=["products"])

STAFF_ROLES = {"pv_officer", "safety_scientist", "regulatory_affairs", "medical_monitor", "qppv", "db_manager", "it_admin"}


class ProductCreate(BaseModel):
    name: str
    active_ingredient: str
    authorization_number: Optional[str] = None
    sponsor_company: Optional[str] = None
    smpc_events_json: Optional[str] = None


class ProductOut(BaseModel):
    id: str
    name: str
    active_ingredient: str
    authorization_number: Optional[str]
    sponsor_company: Optional[str]
    smpc_events_json: Optional[str]
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
@router.get("/", response_model=List[ProductOut])
async def list_products(
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Product).order_by(Product.created_at.desc()))
    return result.scalars().all()


@router.post("/", response_model=ProductOut, status_code=201)
async def create_product(
    req: ProductCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in STAFF_ROLES:
        raise HTTPException(403, "Insufficient permissions")
    product = Product(id=str(uuid.uuid4()), created_at=datetime.now(timezone.utc), **req.model_dump())
    db.add(product)
    await db.commit()
    await db.refresh(product)
    return product


@router.get("/{product_id}", response_model=ProductOut)
async def get_product(
    product_id: str,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Product).where(Product.id == product_id))
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(404, "Product not found")
    return p


@router.patch("/{product_id}", response_model=ProductOut)
async def update_product(
    product_id: str,
    req: ProductCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in STAFF_ROLES:
        raise HTTPException(403, "Insufficient permissions")
    result = await db.execute(select(Product).where(Product.id == product_id))
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(404, "Product not found")
    for k, v in req.model_dump(exclude_unset=True).items():
        setattr(p, k, v)
    await db.commit()
    await db.refresh(p)
    return p
