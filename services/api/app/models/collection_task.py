"""采集任务数据模型"""

from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class CollectionTask(BaseModel):
    """数据采集任务定义"""

    __tablename__ = "collection_tasks"

    name: Mapped[str] = mapped_column(String(255), nullable=False, comment="任务名")
    spider_name: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="爬虫标识"
    )
    cron_expression: Mapped[Optional[str]] = mapped_column(
        String(100), comment="Cron 表达式"
    )
    is_enabled: Mapped[bool] = mapped_column(
        Boolean, default=True, comment="启用状态"
    )
    config: Mapped[Dict[str, Any]] = mapped_column(
        JSONB, default=dict, comment="采集源配置 (URL、头信息等)"
    )
    group_name: Mapped[Optional[str]] = mapped_column(
        String(100), comment="任务分组（按厂商/类型）"
    )
    last_run_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), comment="上次执行时间"
    )
    next_run_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), comment="下次执行时间"
    )

    def __repr__(self) -> str:
        return f"<CollectionTask {self.name}>"
