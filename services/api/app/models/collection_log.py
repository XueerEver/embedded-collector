"""采集日志数据模型"""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class CollectionLog(BaseModel):
    """采集任务执行日志"""

    __tablename__ = "collection_logs"

    task_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("collection_tasks.id", ondelete="CASCADE"),
        nullable=False,
        comment="关联任务 ID",
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, comment="开始时间"
    )
    finished_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), comment="结束时间"
    )
    duration_ms: Mapped[Optional[int]] = mapped_column(
        Integer, comment="耗时（毫秒）"
    )
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, comment="success / partial / failed"
    )
    items_collected: Mapped[int] = mapped_column(
        Integer, default=0, comment="采集数量"
    )
    error_message: Mapped[Optional[str]] = mapped_column(Text, comment="错误信息")
    error_traceback: Mapped[Optional[str]] = mapped_column(Text, comment="错误堆栈")
    retry_count: Mapped[int] = mapped_column(Integer, default=0, comment="重试次数")

    def __repr__(self) -> str:
        return f"<CollectionLog task={self.task_id} status={self.status}>"
