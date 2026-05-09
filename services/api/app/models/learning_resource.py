"""学习资源数据模型"""

import uuid
from typing import TYPE_CHECKING, Any, Dict, List, Optional

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.product import Product


class LearningResource(BaseModel):
    """视频、教程、文档等学习资源"""

    __tablename__ = "learning_resources"

    product_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("products.id", ondelete="SET NULL"),
        comment="关联产品 ID",
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False, comment="标题")
    url: Mapped[str] = mapped_column(Text, nullable=False, comment="原始链接")
    platform: Mapped[Optional[str]] = mapped_column(
        String(50), comment="B站 / YouTube / CSDN / 知乎 / 官网"
    )
    type: Mapped[Optional[str]] = mapped_column(
        String(20), comment="video / article / document"
    )
    duration_seconds: Mapped[Optional[int]] = mapped_column(
        Integer, comment="视频时长（秒）"
    )
    author: Mapped[Optional[str]] = mapped_column(String(255), comment="作者/UP主")
    resource_metadata: Mapped[Dict[str, Any]] = mapped_column(
        JSONB,
        default=dict,
        comment="{play_count, like_count, quality_score, cover_url}",
    )
    summary: Mapped[Optional[str]] = mapped_column(Text, comment="内容摘要")
    tags: Mapped[List[str]] = mapped_column(JSONB, default=list, comment="AI 标签")
    learning_path_step: Mapped[Optional[str]] = mapped_column(
        String(100), comment="学习路径步骤（新手入门/外设驱动/中间件协议栈/进阶特性/综合实战）"
    )

    # 关系
    product: Mapped[Optional["Product"]] = relationship(
        "Product", back_populates="learning_resources"
    )

    def __repr__(self) -> str:
        return f"<LearningResource {self.title[:30]}... [{self.platform}]>"
