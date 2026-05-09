"""采集源健康监控 (DC-06)

功能：
- 计算各采集任务的近期成功率
- 检测连续失败的任务
- 提供健康状态摘要（用于仪表盘和告警）
"""

import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.collection_log import CollectionLog
from app.models.collection_task import CollectionTask

logger = logging.getLogger(__name__)

TZ = timezone(timedelta(hours=8))


async def get_task_health(
    db: AsyncSession, task_id: str, lookback_hours: int = 24
) -> Dict[str, Any]:
    """获取单个采集任务的健康状态"""
    since = datetime.now(TZ) - timedelta(hours=lookback_hours)

    # 最近执行日志
    result = await db.execute(
        select(CollectionLog)
        .where(
            CollectionLog.task_id == task_id,
            CollectionLog.started_at >= since,
        )
        .order_by(CollectionLog.started_at.desc())
        .limit(20)
    )
    logs = result.scalars().all()

    if not logs:
        return {
            "task_id": task_id,
            "total_runs": 0,
            "success_rate": None,
            "success_count": 0,
            "fail_count": 0,
            "partial_count": 0,
            "consecutive_failures": 0,
            "status": "no_data",
        }

    total = len(logs)
    success_count = sum(1 for log in logs if log.status == "success")
    fail_count = sum(1 for log in logs if log.status == "failed")
    partial_count = sum(1 for log in logs if log.status == "partial")

    # 连续失败计数（从最新开始）
    consecutive_fails = 0
    for log in logs:
        if log.status == "failed":
            consecutive_fails += 1
        else:
            break

    success_rate = (success_count / total * 100) if total > 0 else 0

    # 状态判定
    if consecutive_fails >= 3:
        overall_status = "critical"
    elif consecutive_fails >= 1:
        overall_status = "warning"
    elif success_rate >= 95:
        overall_status = "healthy"
    else:
        overall_status = "degraded"

    return {
        "task_id": task_id,
        "total_runs": total,
        "success_rate": round(success_rate, 1),
        "success_count": success_count,
        "fail_count": fail_count,
        "partial_count": partial_count,
        "consecutive_failures": consecutive_fails,
        "status": overall_status,
        "lookback_hours": lookback_hours,
    }


async def get_all_tasks_health(
    db: AsyncSession, lookback_hours: int = 24
) -> List[Dict[str, Any]]:
    """获取所有采集任务的健康状态"""
    result = await db.execute(select(CollectionTask))
    tasks = result.scalars().all()

    health = []
    for task in tasks:
        task_health = await get_task_health(db, str(task.id), lookback_hours)
        task_health["task_name"] = task.name
        task_health["spider_name"] = task.spider_name
        health.append(task_health)

    return health


async def get_health_summary(
    db: AsyncSession, lookback_hours: int = 24
) -> Dict[str, Any]:
    """获取全局采集健康摘要"""
    health_list = await get_all_tasks_health(db, lookback_hours)

    total_tasks = len(health_list)
    active_tasks = sum(1 for h in health_list if h["total_runs"] > 0)
    healthy_tasks = sum(1 for h in health_list if h["status"] == "healthy")
    warning_tasks = sum(1 for h in health_list if h["status"] == "warning")
    critical_tasks = sum(1 for h in health_list if h["status"] == "critical")

    # 全局成功率（加权平均）
    total_runs = sum(h["total_runs"] for h in health_list)
    total_success = sum(h["success_count"] for h in health_list)
    overall_rate = round(total_success / total_runs * 100, 1) if total_runs > 0 else None

    return {
        "total_tasks": total_tasks,
        "active_tasks": active_tasks,
        "healthy_tasks": healthy_tasks,
        "warning_tasks": warning_tasks,
        "critical_tasks": critical_tasks,
        "overall_success_rate": overall_rate,
        "lookback_hours": lookback_hours,
        "tasks": health_list,
    }
