"""厂商管理 API — 增删改查"""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.manufacturer import Manufacturer
from app.models.product import Product
from app.models.user import User
from app.schemas.manufacturer import (
    ManufacturerCreate,
    ManufacturerListResponse,
    ManufacturerResponse,
    ManufacturerUpdate,
)
from app.schemas.product import ProductResponse

router = APIRouter(prefix="/manufacturers", tags=["厂商管理"])


@router.get("", response_model=ManufacturerListResponse)
async def list_manufacturers(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    category: Optional[str] = Query(None, description="按分类筛选"),
    keyword: Optional[str] = Query(None, description="按名称搜索"),
    db: AsyncSession = Depends(get_db),
):
    """获取厂商列表，支持分页和筛选"""
    query = select(Manufacturer)
    count_query = select(func.count(Manufacturer.id))

    if category:
        query = query.where(Manufacturer.category == category)
        count_query = count_query.where(Manufacturer.category == category)
    if keyword:
        pattern = f"%{keyword}%"
        query = query.where(
            (Manufacturer.name.ilike(pattern)) |
            (Manufacturer.short_name.ilike(pattern)) |
            (Manufacturer.name_en.ilike(pattern))
        )
        count_query = count_query.where(
            (Manufacturer.name.ilike(pattern)) |
            (Manufacturer.short_name.ilike(pattern)) |
            (Manufacturer.name_en.ilike(pattern))
        )

    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    result = await db.execute(
        query.order_by(Manufacturer.name).offset((page - 1) * page_size).limit(page_size)
    )
    manufacturers = result.scalars().all()

    return ManufacturerListResponse(
        items=[ManufacturerResponse.model_validate(m) for m in manufacturers],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{manufacturer_id}", response_model=ManufacturerResponse)
async def get_manufacturer(
    manufacturer_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """获取厂商详情"""
    result = await db.execute(
        select(Manufacturer).where(Manufacturer.id == manufacturer_id)
    )
    manufacturer = result.scalar_one_or_none()
    if manufacturer is None:
        raise HTTPException(status_code=404, detail="厂商不存在")
    return ManufacturerResponse.model_validate(manufacturer)


@router.get("/{manufacturer_id}/products", response_model=list[ProductResponse])
async def get_manufacturer_products(
    manufacturer_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """获取厂商的产品树（按系列分组）"""
    result = await db.execute(
        select(Manufacturer).where(Manufacturer.id == manufacturer_id)
    )
    manufacturer = result.scalar_one_or_none()
    if manufacturer is None:
        raise HTTPException(status_code=404, detail="厂商不存在")

    result = await db.execute(
        select(Product)
        .where(Product.manufacturer_id == manufacturer_id)
        .order_by(Product.series, Product.name)
    )
    products = result.scalars().all()
    return [ProductResponse.model_validate(p) for p in products]


@router.post("", response_model=ManufacturerResponse, status_code=status.HTTP_201_CREATED)
async def create_manufacturer(
    body: ManufacturerCreate,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """创建新厂商（需登录）"""
    manufacturer = Manufacturer(**body.model_dump())
    db.add(manufacturer)
    await db.flush()
    await db.refresh(manufacturer)
    return ManufacturerResponse.model_validate(manufacturer)


@router.patch("/{manufacturer_id}", response_model=ManufacturerResponse)
async def update_manufacturer(
    manufacturer_id: UUID,
    body: ManufacturerUpdate,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """更新厂商信息（需登录）"""
    result = await db.execute(
        select(Manufacturer).where(Manufacturer.id == manufacturer_id)
    )
    manufacturer = result.scalar_one_or_none()
    if manufacturer is None:
        raise HTTPException(status_code=404, detail="厂商不存在")

    update_data = body.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(manufacturer, key, value)

    await db.flush()
    await db.refresh(manufacturer)
    return ManufacturerResponse.model_validate(manufacturer)


@router.delete("/{manufacturer_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_manufacturer(
    manufacturer_id: UUID,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """删除厂商（需登录）"""
    result = await db.execute(
        select(Manufacturer).where(Manufacturer.id == manufacturer_id)
    )
    manufacturer = result.scalar_one_or_none()
    if manufacturer is None:
        raise HTTPException(status_code=404, detail="厂商不存在")
    await db.delete(manufacturer)
    await db.flush()
