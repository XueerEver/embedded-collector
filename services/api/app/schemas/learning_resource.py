"""学习资源 Schema — 请求与响应模型"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class LearningResourceCreate(BaseModel):
    """创建学习资源请求 — 接受前端 JSON 中的 'metadata' 键"""
    product_id: Optional[UUID] = Field(None, description="关联产品 ID")
    title: str = Field(..., max_length=500, description="标题")
    url: str = Field(..., description="原始链接")
    platform: Optional[str] = Field(None, max_length=50, description="B站 / YouTube / CSDN / 知乎 / 官网")
    type: Optional[str] = Field(None, max_length=20, description="video / article / document")
    duration_seconds: Optional[int] = Field(None, description="视频时长（秒）")
    author: Optional[str] = Field(None, max_length=255, description="作者/UP主")
    resource_metadata: Dict[str, Any] = Field(
        default_factory=dict,
        validation_alias="metadata",
        description="{play_count, like_count, quality_score, cover_url}",
    )
    summary: Optional[str] = Field(None, description="内容摘要")
    tags: List[str] = Field(default_factory=list, description="AI 标签")
    learning_path_step: Optional[str] = Field(None, max_length=100, description="学习路径步骤")


class LearningResourceUpdate(BaseModel):
    """更新学习资源请求（全可选）"""
    product_id: Optional[UUID] = None
    title: Optional[str] = Field(None, max_length=500)
    url: Optional[str] = None
    platform: Optional[str] = Field(None, max_length=50)
    type: Optional[str] = Field(None, max_length=20)
    duration_seconds: Optional[int] = None
    author: Optional[str] = Field(None, max_length=255)
    resource_metadata: Optional[Dict[str, Any]] = Field(None, validation_alias="metadata")
    summary: Optional[str] = None
    tags: Optional[List[str]] = None
    learning_path_step: Optional[str] = Field(None, max_length=100)


class LearningResourceResponse(BaseModel):
    """学习资源响应 — 输出 JSON 中的 'metadata' 键"""
    id: UUID
    product_id: Optional[UUID] = None
    title: str
    url: str
    platform: Optional[str] = None
    type: Optional[str] = None
    duration_seconds: Optional[int] = None
    author: Optional[str] = None
    resource_metadata: Dict[str, Any] = Field(
        default_factory=dict,
        serialization_alias="metadata",
    )
    summary: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    learning_path_step: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class LearningResourceListResponse(BaseModel):
    """学习资源列表响应"""
    items: List[LearningResourceResponse]
    total: int
    page: int
    page_size: int


class LearningPathStep(BaseModel):
    """学习路径中的一步"""
    step: str
    label: str
    order: int
    description: str


class LearningPathGroup(BaseModel):
    """按学习路径步骤分组的资源"""
    step: LearningPathStep
    resources: List[LearningResourceResponse] = Field(default_factory=list)


class ProductLearningPath(BaseModel):
    """产品的完整学习路径"""
    product_id: UUID
    product_name: str
    groups: List[LearningPathGroup] = Field(default_factory=list)
