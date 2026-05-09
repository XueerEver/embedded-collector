"""资讯数据模型"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class Article(BaseModel):
    """采集的资讯/文章"""

    __tablename__ = "articles"

    title: Mapped[str] = mapped_column(String(500), nullable=False, comment="标题")
    summary: Mapped[Optional[str]] = mapped_column(Text, comment="AI 生成摘要 (≤200 字)")
    content_snippet: Mapped[Optional[str]] = mapped_column(
        Text, comment="内容片段（前 1000 字）"
    )
    url: Mapped[str] = mapped_column(
        Text, nullable=False, unique=True, comment="原始链接（去重键）"
    )
    source: Mapped[str] = mapped_column(String(255), nullable=False, comment="来源站点")
    source_type: Mapped[str] = mapped_column(
        String(20), nullable=False, comment="news / video / tutorial / blog / github"
    )
    author: Mapped[Optional[str]] = mapped_column(String(255), comment="作者")
    published_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), comment="原始发布时间"
    )
    collected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(),
        nullable=False,
        comment="采集时间",
    )
    tags: Mapped[List[str]] = mapped_column(JSONB, default=list, comment="标签数组")
    sentiment: Mapped[Optional[str]] = mapped_column(
        String(10), comment="positive / negative / neutral"
    )
    entities: Mapped[Dict[str, Any]] = mapped_column(
        JSONB,
        default=dict,
        comment="{manufacturers: [UUID], products: [UUID], technologies: [string]}",
    )
    like_count: Mapped[int] = mapped_column(Integer, default=0, comment="点赞数")
    comment_count: Mapped[int] = mapped_column(Integer, default=0, comment="评论数")
    language: Mapped[str] = mapped_column(
        String(10), default="zh-CN", comment="语言代码"
    )
    raw_html_hash: Mapped[Optional[str]] = mapped_column(
        String(64), comment="原始 HTML 哈希（用于变更检测）"
    )

    def __repr__(self) -> str:
        return f"<Article {self.title[:30]}...>"
