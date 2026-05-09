"""学习资源 API — 增删改查 + 学习路径聚合 (LRC-01/02/03)"""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.learning_resource import LearningResource
from app.models.product import Product
from app.models.user import User
from app.schemas.learning_resource import (
    LearningPathGroup,
    LearningPathStep,
    LearningResourceCreate,
    LearningResourceListResponse,
    LearningResourceResponse,
    LearningResourceUpdate,
    ProductLearningPath,
)

router = APIRouter(prefix="/learning-resources", tags=["学习资源"])

# 标准学习路径定义
LEARNING_PATH_STEPS: list[dict] = [
    {"step": "beginner", "label": "新手入门", "order": 1,
     "description": "开发环境搭建、Hello World / 点灯程序"},
    {"step": "peripheral", "label": "外设驱动", "order": 2,
     "description": "GPIO / UART / SPI / I2C / Timer / PWM / ADC"},
    {"step": "middleware", "label": "中间件与协议栈", "order": 3,
     "description": "RTOS 移植、文件系统、TCP/IP、MQTT、BLE"},
    {"step": "advanced", "label": "进阶特性", "order": 4,
     "description": "低功耗、安全启动、OTA、DSP/ML 加速"},
    {"step": "project", "label": "综合实战项目", "order": 5,
     "description": "完整项目教程，端到端实战"},
]


@router.get("/steps/list", response_model=list[LearningPathStep])
async def list_learning_path_steps():
    """获取可用学习路径步骤定义"""
    return [LearningPathStep(**s) for s in LEARNING_PATH_STEPS]


@router.get("/by-product/{product_id}", response_model=ProductLearningPath)
async def get_product_learning_path(
    product_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """获取产品的学习路径（按步骤分组，按质量评分排序）"""
    prod_result = await db.execute(
        select(Product).where(Product.id == product_id)
    )
    product = prod_result.scalar_one_or_none()
    if product is None:
        raise HTTPException(status_code=404, detail="产品不存在")

    result = await db.execute(
        select(LearningResource)
        .where(LearningResource.product_id == product_id)
        .order_by(LearningResource.learning_path_step, LearningResource.created_at.desc())
    )
    resources = result.scalars().all()

    # 按 learning_path_step 分组
    step_map: dict[str, list[LearningResource]] = {}
    for r in resources:
        step_key = r.learning_path_step or "other"
        step_map.setdefault(step_key, []).append(r)

    # 构建分组响应，按质量评分排序
    groups: list[LearningPathGroup] = []
    for path_def in LEARNING_PATH_STEPS:
        step_key = path_def["step"]
        resources_in_step = step_map.get(step_key, [])

        resources_in_step.sort(
            key=lambda r: r.resource_metadata.get("quality_score", 0) or 0,
            reverse=True,
        )

        groups.append(LearningPathGroup(
            step=LearningPathStep(**path_def),
            resources=[LearningResourceResponse.model_validate(r) for r in resources_in_step],
        ))

    # 添加未分类的资源
    if "other" in step_map:
        groups.append(LearningPathGroup(
            step=LearningPathStep(
                step="other", label="未分类", order=99,
                description="尚未归类到具体学习路径步骤的资源",
            ),
            resources=[LearningResourceResponse.model_validate(r) for r in step_map["other"]],
        ))

    return ProductLearningPath(
        product_id=product_id,
        product_name=product.name,
        groups=groups,
    )


@router.get("", response_model=LearningResourceListResponse)
async def list_learning_resources(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    product_id: Optional[UUID] = Query(None, description="按产品筛选"),
    platform: Optional[str] = Query(None, description="按平台筛选"),
    resource_type: Optional[str] = Query(None, alias="type", description="video/article/document"),
    learning_path_step: Optional[str] = Query(None, description="按学习路径步骤筛选"),
    db: AsyncSession = Depends(get_db),
):
    """获取学习资源列表，支持多条件筛选与分页"""
    conditions = []
    if product_id:
        conditions.append(LearningResource.product_id == product_id)
    if platform:
        conditions.append(LearningResource.platform == platform)
    if resource_type:
        conditions.append(LearningResource.type == resource_type)
    if learning_path_step:
        conditions.append(LearningResource.learning_path_step == learning_path_step)

    count_query = select(func.count(LearningResource.id))
    if conditions:
        count_query = count_query.where(*conditions)

    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    query = select(LearningResource).order_by(LearningResource.created_at.desc())
    if conditions:
        query = query.where(*conditions)
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    resources = result.scalars().all()

    return LearningResourceListResponse(
        items=[LearningResourceResponse.model_validate(r) for r in resources],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{resource_id}", response_model=LearningResourceResponse)
async def get_learning_resource(
    resource_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """获取学习资源详情"""
    result = await db.execute(
        select(LearningResource).where(LearningResource.id == resource_id)
    )
    resource = result.scalar_one_or_none()
    if resource is None:
        raise HTTPException(status_code=404, detail="学习资源不存在")
    return LearningResourceResponse.model_validate(resource)


@router.post("", response_model=LearningResourceResponse, status_code=status.HTTP_201_CREATED)
async def create_learning_resource(
    body: LearningResourceCreate,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """创建学习资源（需登录）"""
    resource = LearningResource(**body.model_dump())
    db.add(resource)
    await db.flush()
    await db.refresh(resource)
    return LearningResourceResponse.model_validate(resource)


@router.patch("/{resource_id}", response_model=LearningResourceResponse)
async def update_learning_resource(
    resource_id: UUID,
    body: LearningResourceUpdate,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """更新学习资源（需登录）"""
    result = await db.execute(
        select(LearningResource).where(LearningResource.id == resource_id)
    )
    resource = result.scalar_one_or_none()
    if resource is None:
        raise HTTPException(status_code=404, detail="学习资源不存在")

    update_data = body.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(resource, key, value)

    await db.flush()
    await db.refresh(resource)
    return LearningResourceResponse.model_validate(resource)


@router.delete("/{resource_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_learning_resource(
    resource_id: UUID,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """删除学习资源（需登录）"""
    result = await db.execute(
        select(LearningResource).where(LearningResource.id == resource_id)
    )
    resource = result.scalar_one_or_none()
    if resource is None:
        raise HTTPException(status_code=404, detail="学习资源不存在")
    await db.delete(resource)
    await db.flush()
