"""标签数据模型"""

from typing import Optional

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class Tag(BaseModel):
    """技术/商业/自定义标签"""

    __tablename__ = "tags"

    name: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False, comment="标签名"
    )
    category: Mapped[str] = mapped_column(
        String(20), nullable=False, comment="tech(技术标签) / business(商业标签) / custom(自定义)"
    )
    description: Mapped[Optional[str]] = mapped_column(Text, comment="标签说明")
    color: Mapped[Optional[str]] = mapped_column(String(7), comment="标签颜色 (#HEX)")

    def __repr__(self) -> str:
        return f"<Tag {self.name} [{self.category}]>"
