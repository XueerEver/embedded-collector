"""厂商数据模型"""

import uuid
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.product import Product


class Manufacturer(BaseModel):
    """嵌入式厂商"""

    __tablename__ = "manufacturers"

    name: Mapped[str] = mapped_column(String(255), nullable=False, comment="官方全称")
    name_en: Mapped[Optional[str]] = mapped_column(String(255), comment="英文名")
    short_name: Mapped[Optional[str]] = mapped_column(String(50), comment="常用简称")
    logo_url: Mapped[Optional[str]] = mapped_column(Text, comment="Logo 图片 URL")
    country: Mapped[Optional[str]] = mapped_column(String(100), comment="国别")
    website: Mapped[Optional[str]] = mapped_column(String(500), comment="官网 URL")
    stock_code: Mapped[Optional[str]] = mapped_column(String(50), comment="股票代码")
    founded_year: Mapped[Optional[int]] = mapped_column(Integer, comment="成立年份")
    description: Mapped[Optional[str]] = mapped_column(Text, comment="厂商描述")
    category: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="MCU厂商/MPU厂商/模组厂商/工具链厂商/OS厂商/开发板厂商",
    )
    tags: Mapped[List[str]] = mapped_column(JSONB, default=list, comment="标签数组")
    swot: Mapped[Optional[dict]] = mapped_column(
        JSONB, comment="优势/劣势/机会/威胁 AI分析结果"
    )
    score_tech: Mapped[Optional[float]] = mapped_column(comment="技术领导力评分 (0-100)")
    score_ecosystem: Mapped[Optional[float]] = mapped_column(comment="生态完善度评分 (0-100)")
    score_supply: Mapped[Optional[float]] = mapped_column(comment="供货稳定性评分 (0-100)")
    score_market: Mapped[Optional[float]] = mapped_column(comment="市场热度评分 (0-100)")
    score_total: Mapped[Optional[float]] = mapped_column(comment="加权总分 (0-100)")

    # 关系
    products: Mapped[List["Product"]] = relationship(
        "Product", back_populates="manufacturer", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Manufacturer {self.short_name or self.name}>"
