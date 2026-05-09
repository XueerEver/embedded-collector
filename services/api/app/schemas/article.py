"""资讯 Schema — 请求与响应模型"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class ArticleBase(BaseModel):
    """资讯基础字段"""
    title: str = Field(..., max_length=500, description="标题")
    summary: Optional[str] = Field(None, description="AI 生成摘要")
    content_snippet: Optional[str] = Field(None, description="内容片段")
    url: str = Field(..., description="原始链接")
    source: str = Field(..., max_length=255, description="来源站点")
    source_type: str = Field(..., description="news / video / tutorial / blog / github")
    author: Optional[str] = Field(None, max_length=255, description="作者")
    published_at: Optional[datetime] = Field(None, description="原始发布时间")
    tags: List[str] = Field(default_factory=list, description="标签数组")
    sentiment: Optional[str] = Field(None, description="positive / negative / neutral")
    entities: Dict[str, Any] = Field(default_factory=dict, description="关联实体")
    like_count: int = Field(0, description="点赞数")
    comment_count: int = Field(0, description="评论数")
    language: str = Field("zh-CN", description="语言代码")


class ArticleCreate(ArticleBase):
    """创建资讯请求"""
    pass


class ArticleUpdate(BaseModel):
    """更新资讯请求"""
    title: Optional[str] = Field(None, max_length=500)
    summary: Optional[str] = None
    content_snippet: Optional[str] = None
    tags: Optional[List[str]] = None
    sentiment: Optional[str] = None
    entities: Optional[Dict[str, Any]] = None
    like_count: Optional[int] = None
    comment_count: Optional[int] = None


class ArticleResponse(ArticleBase):
    """资讯响应"""
    id: UUID
    collected_at: datetime
    raw_html_hash: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ArticleListResponse(BaseModel):
    """资讯列表响应"""
    items: List[ArticleResponse]
    total: int
    page: int
    page_size: int
