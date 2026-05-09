"""管理后台 API — 统计数据、采集任务/日志查询、评分管理"""

from datetime import datetime, timedelta, timezone
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.collection_log import CollectionLog
from app.models.collection_task import CollectionTask
from app.models.manufacturer import Manufacturer
from app.models.product import Product
from app.models.article import Article
from app.models.tag import Tag
from app.models.user import User
from app.schemas.admin import (
    AdminStats,
    CollectionLogItem,
    CollectionTaskItem,
    ScoringWeightItem,
)
from app.services import scoring
from app.services import health_monitor
from app.services import notifications

router = APIRouter(prefix="/admin", tags=["管理后台"])

TZ = timezone(timedelta(hours=8))


@router.get("/stats", response_model=AdminStats)
async def get_admin_stats(
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """获取仪表盘统计数据"""
    # 厂商总数
    man_result = await db.execute(select(func.count(Manufacturer.id)))
    manufacturers_count = man_result.scalar() or 0

    # 产品总数
    prod_result = await db.execute(select(func.count(Product.id)))
    products_count = prod_result.scalar() or 0

    # 资讯总数
    art_result = await db.execute(select(func.count(Article.id)))
    articles_count = art_result.scalar() or 0

    # 今日采集资讯数
    tz_utc = timezone(timedelta(hours=8))
    today_start = datetime.now(tz_utc).replace(hour=0, minute=0, second=0, microsecond=0)
    art_today_result = await db.execute(
        select(func.count(Article.id)).where(Article.collected_at >= today_start)
    )
    articles_today = art_today_result.scalar() or 0

    # 标签总数
    tag_result = await db.execute(select(func.count(Tag.id)))
    tags_count = tag_result.scalar() or 0

    return AdminStats(
        manufacturers_count=manufacturers_count,
        products_count=products_count,
        articles_count=articles_count,
        articles_today=articles_today,
        tags_count=tags_count,
    )


@router.get("/collection-tasks", response_model=list[CollectionTaskItem])
async def list_collection_tasks(
    enabled_only: bool = Query(False, description="仅显示启用的任务"),
    group_name: Optional[str] = Query(None, description="按分组筛选"),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """获取采集任务列表（从主数据库读取）"""
    query = select(CollectionTask).order_by(CollectionTask.name)
    if enabled_only:
        query = query.where(CollectionTask.is_enabled == True)
    if group_name:
        query = query.where(CollectionTask.group_name == group_name)
    result = await db.execute(query)
    tasks = result.scalars().all()
    return [CollectionTaskItem.model_validate(t) for t in tasks]


@router.get("/collection-tasks/{task_id}/logs", response_model=list[CollectionLogItem])
async def list_task_logs(
    task_id: UUID,
    limit: int = Query(20, ge=1, le=100, description="每页数量"),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """获取指定采集任务的执行日志"""
    result = await db.execute(
        select(CollectionLog)
        .where(CollectionLog.task_id == task_id)
        .order_by(CollectionLog.started_at.desc())
        .limit(limit)
    )
    logs = result.scalars().all()
    return [CollectionLogItem.model_validate(log) for log in logs]


# ========== 评分权重配置（文件持久化） ==========


@router.get("/scoring-weights", response_model=list[ScoringWeightItem])
async def get_scoring_weights(
    _current_user: User = Depends(get_current_user),
):
    """获取评分权重配置"""
    weights = scoring.load_weights()
    return [ScoringWeightItem(**w) for w in weights]


@router.put("/scoring-weights")
async def update_scoring_weights(
    weights: list[ScoringWeightItem],
    _current_user: User = Depends(get_current_user),
):
    """更新评分权重配置（需验证权重总和 = 100）"""
    total = sum(w.weight for w in weights)
    if total != 100:
        from fastapi import HTTPException
        raise HTTPException(status_code=422, detail=f"权重总和必须为 100，当前为 {total}")
    scoring.save_weights([w.model_dump() for w in weights])
    return {"message": "权重配置已保存", "weights": weights}


@router.post("/compute-scores")
async def compute_product_scores(
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """触发全量产品资料丰富度评分计算"""
    result = await scoring.compute_all_product_scores(db)
    await db.commit()
    return {"message": f"评分完成，更新 {result['updated']} 个产品", "result": result}


# ========== 采集健康监控 (DC-06) ==========


@router.get("/collection-health")
async def get_collection_health(
    lookback_hours: int = Query(24, ge=1, le=720, description="回溯时长（小时）"),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """获取采集源健康状态汇总"""
    return await health_monitor.get_health_summary(db, lookback_hours)


@router.get("/collection-health/{task_id}")
async def get_task_health_detail(
    task_id: UUID,
    lookback_hours: int = Query(24, ge=1, le=720),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """获取单个采集任务的健康详情"""
    return await health_monitor.get_task_health(db, str(task_id), lookback_hours)


# ========== 通知配置 (FE-06) ==========


@router.get("/notification-config")
async def get_notification_config(
    _current_user: User = Depends(get_current_user),
):
    """获取通知配置"""
    return notifications.load_config()


@router.put("/notification-config")
async def update_notification_config(
    config: dict,
    _current_user: User = Depends(get_current_user),
):
    """更新通知配置"""
    notifications.save_config(config)
    return {"message": "通知配置已保存", "config": config}


@router.post("/notification-test")
async def test_notification(
    channel: str = Query("email", description="email / webhook"),
    _current_user: User = Depends(get_current_user),
):
    """发送测试通知"""
    title = f"[测试] 嵌入式厂商平台通知测试"
    body = f"这是一条来自嵌入式厂商信息采集平台的通知测试（{channel}）。\n发送时间: {datetime.now(TZ).isoformat()}"
    if channel == "email":
        ok = await notifications.send_email(title, body)
    elif channel == "webhook":
        ok = await notifications.send_webhook(title, body, "markdown")
    else:
        ok = False
    return {"channel": channel, "sent": ok}
