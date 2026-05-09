"""管理后台 Schema — 仪表盘统计、采集任务/日志"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class AdminStats(BaseModel):
    """仪表盘统计数据"""
    manufacturers_count: int = 0
    products_count: int = 0
    articles_count: int = 0
    articles_today: int = 0
    tags_count: int = 0


class CollectionTaskItem(BaseModel):
    """采集任务摘要（用于后台列表）"""
    id: UUID
    name: str
    spider_name: str
    cron_expression: Optional[str] = None
    is_enabled: bool
    group_name: Optional[str] = None
    last_run_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class CollectionLogItem(BaseModel):
    """采集日志摘要"""
    id: UUID
    task_id: UUID
    started_at: datetime
    finished_at: Optional[datetime] = None
    duration_ms: Optional[int] = None
    status: str
    items_collected: int
    error_message: Optional[str] = None
    error_traceback: Optional[str] = None

    model_config = {"from_attributes": True}


class ScoringWeightItem(BaseModel):
    """评分维度权重"""
    name: str
    label: str
    weight: int
    description: str
