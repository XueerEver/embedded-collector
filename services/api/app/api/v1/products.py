"""产品管理 API — 增删改查"""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.product import Product
from app.models.user import User
from app.schemas.product import (
    ProductCreate,
    ProductListResponse,
    ProductResponse,
    ProductUpdate,
)

router = APIRouter(prefix="/products", tags=["产品管理"])


@router.get("", response_model=ProductListResponse)
async def list_products(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    manufacturer_id: Optional[UUID] = Query(None, description="按厂商筛选"),
    category: Optional[str] = Query(None, description="按分类筛选"),
    status: Optional[str] = Query(None, description="按产品状态筛选"),
    grade: Optional[str] = Query(None, description="按资料丰富度等级筛选 S/A/B/C/D"),
    keyword: Optional[str] = Query(None, description="按产品名称搜索"),
    db: AsyncSession = Depends(get_db),
):
    """获取产品列表，支持分页和多条件筛选"""
    query = select(Product)
    count_query = select(func.count(Product.id))

    if manufacturer_id:
        query = query.where(Product.manufacturer_id == manufacturer_id)
        count_query = count_query.where(Product.manufacturer_id == manufacturer_id)
    if category:
        query = query.where(Product.category == category)
        count_query = count_query.where(Product.category == category)
    if status:
        query = query.where(Product.status == status)
        count_query = count_query.where(Product.status == status)
    if grade:
        query = query.where(Product.document_richness_grade == grade)
        count_query = count_query.where(Product.document_richness_grade == grade)
    if keyword:
        pattern = f"%{keyword}%"
        query = query.where(Product.name.ilike(pattern))
        count_query = count_query.where(Product.name.ilike(pattern))

    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    result = await db.execute(
        query.order_by(Product.name).offset((page - 1) * page_size).limit(page_size)
    )
    products = result.scalars().all()

    return ProductListResponse(
        items=[ProductResponse.model_validate(p) for p in products],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/compare", response_model=list[ProductResponse])
async def compare_products(
    ids: str = Query(..., description="产品 ID 列表，逗号分隔（2-5个）"),
    db: AsyncSession = Depends(get_db),
):
    """产品对比：批量获取 2-5 个产品的详细信息"""
    id_list = [UUID(pid.strip()) for pid in ids.split(",") if pid.strip()]
    if len(id_list) < 2:
        raise HTTPException(status_code=400, detail="至少需要 2 个产品进行对比")
    if len(id_list) > 5:
        raise HTTPException(status_code=400, detail="最多支持 5 个产品同时对比")

    result = await db.execute(
        select(Product).where(Product.id.in_(id_list)).order_by(Product.name)
    )
    products = result.scalars().all()

    if len(products) != len(id_list):
        found_ids = {p.id for p in products}
        missing = [str(pid) for pid in id_list if pid not in found_ids]
        raise HTTPException(status_code=404, detail=f"产品不存在: {missing}")

    return [ProductResponse.model_validate(p) for p in products]


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """获取产品详情"""
    result = await db.execute(
        select(Product).where(Product.id == product_id)
    )
    product = result.scalar_one_or_none()
    if product is None:
        raise HTTPException(status_code=404, detail="产品不存在")
    return ProductResponse.model_validate(product)


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    body: ProductCreate,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """创建新产品（需登录）"""
    product = Product(**body.model_dump())
    db.add(product)
    await db.flush()
    await db.refresh(product)
    return ProductResponse.model_validate(product)


@router.patch("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: UUID,
    body: ProductUpdate,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """更新产品信息（需登录）"""
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if product is None:
        raise HTTPException(status_code=404, detail="产品不存在")

    update_data = body.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(product, key, value)

    await db.flush()
    await db.refresh(product)
    return ProductResponse.model_validate(product)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: UUID,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """删除产品（需登录）"""
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if product is None:
        raise HTTPException(status_code=404, detail="产品不存在")
    await db.delete(product)
    await db.flush()
