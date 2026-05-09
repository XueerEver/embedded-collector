"""产品 Schema — 请求与响应模型"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class ProductBase(BaseModel):
    """产品基础字段"""
    manufacturer_id: UUID = Field(..., description="所属厂商 ID")
    name: str = Field(..., max_length=255, description="产品型号")
    series: Optional[str] = Field(None, max_length=255, description="所属系列")
    category: Optional[str] = Field(None, max_length=100, description="MCU/MPU/SOC/WiFi模组/...")
    status: str = Field("active", description="active / eol / preview")
    description: Optional[str] = Field(None, description="产品描述")
    specs: Dict[str, Any] = Field(default_factory=dict, description="灵活规格参数")
    datasheet_url: Optional[str] = Field(None, description="数据手册链接")
    reference_manual_url: Optional[str] = Field(None, description="参考手册链接")
    document_richness_score: int = Field(0, description="资料丰富度评分 0-100")
    document_richness_grade: Optional[str] = Field(None, description="资料丰富度等级 S/A/B/C/D")
    document_richness_detail: Dict[str, Any] = Field(default_factory=dict, description="各分项得分")


class ProductCreate(ProductBase):
    """创建产品请求"""
    pass


class ProductUpdate(BaseModel):
    """更新产品请求"""
    manufacturer_id: Optional[UUID] = None
    name: Optional[str] = Field(None, max_length=255)
    series: Optional[str] = Field(None, max_length=255)
    category: Optional[str] = Field(None, max_length=100)
    status: Optional[str] = None
    description: Optional[str] = None
    specs: Optional[Dict[str, Any]] = None
    datasheet_url: Optional[str] = None
    reference_manual_url: Optional[str] = None


class ProductResponse(ProductBase):
    """产品响应"""
    id: UUID
    document_richness_score: int = 0
    document_richness_grade: Optional[str] = None
    document_richness_detail: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProductListResponse(BaseModel):
    """产品列表响应"""
    items: List[ProductResponse]
    total: int
    page: int
    page_size: int
