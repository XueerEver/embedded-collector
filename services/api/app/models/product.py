"""产品数据模型"""

import uuid
from typing import TYPE_CHECKING, Any, Dict, List, Optional

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.manufacturer import Manufacturer
    from app.models.learning_resource import LearningResource


class Product(BaseModel):
    """嵌入式产品（芯片/模组/开发板等）"""

    __tablename__ = "products"

    manufacturer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("manufacturers.id", ondelete="CASCADE"),
        nullable=False,
        comment="所属厂商 ID",
    )
    name: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="产品型号，如 STM32F407VET6"
    )
    series: Mapped[Optional[str]] = mapped_column(String(255), comment="所属系列，如 STM32F4")
    category: Mapped[Optional[str]] = mapped_column(
        String(100), comment="MCU/MPU/SOC/WiFi模组/..."
    )
    status: Mapped[str] = mapped_column(
        String(20), default="active", comment="active(量产) / eol(停产) / preview(预发布)"
    )
    description: Mapped[Optional[str]] = mapped_column(Text, comment="产品描述")
    specs: Mapped[Dict[str, Any]] = mapped_column(
        JSONB,
        default=dict,
        comment="灵活规格：core, max_freq_mhz, flash_kb, ram_kb, package, voltage 等",
    )
    datasheet_url: Mapped[Optional[str]] = mapped_column(Text, comment="数据手册链接")
    reference_manual_url: Mapped[Optional[str]] = mapped_column(Text, comment="参考手册链接")
    document_richness_score: Mapped[int] = mapped_column(
        Integer, default=0, comment="资料丰富度总分 (0-100)"
    )
    document_richness_grade: Mapped[Optional[str]] = mapped_column(
        String(1), comment="S/A/B/C/D"
    )
    document_richness_detail: Mapped[dict] = mapped_column(
        JSONB, default=dict, comment="五维分项得分与缺漏列表"
    )

    # 关系
    manufacturer: Mapped["Manufacturer"] = relationship(
        "Manufacturer", back_populates="products"
    )
    learning_resources: Mapped[List["LearningResource"]] = relationship(
        "LearningResource", back_populates="product", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Product {self.name}>"
