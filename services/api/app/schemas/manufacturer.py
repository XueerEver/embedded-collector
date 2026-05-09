"""厂商 Schema — 请求与响应模型"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class ManufacturerBase(BaseModel):
    """厂商基础字段"""
    name: str = Field(..., max_length=255, description="官方全称")
    name_en: Optional[str] = Field(None, max_length=255, description="英文名")
    short_name: Optional[str] = Field(None, max_length=50, description="常用简称")
    logo_url: Optional[str] = Field(None, description="Logo 图片 URL")
    country: Optional[str] = Field(None, max_length=100, description="国别")
    website: Optional[str] = Field(None, max_length=500, description="官网 URL")
    stock_code: Optional[str] = Field(None, max_length=50, description="股票代码")
    founded_year: Optional[int] = Field(None, description="成立年份")
    description: Optional[str] = Field(None, description="厂商描述")
    category: str = Field(..., description="MCU厂商/MPU厂商/模组厂商/工具链厂商/OS厂商/开发板厂商")
    tags: List[str] = Field(default_factory=list, description="标签数组")


class ManufacturerCreate(ManufacturerBase):
    """创建厂商请求"""
    pass


class ManufacturerUpdate(BaseModel):
    """更新厂商请求 — 所有字段可选"""
    name: Optional[str] = Field(None, max_length=255)
    name_en: Optional[str] = Field(None, max_length=255)
    short_name: Optional[str] = Field(None, max_length=50)
    logo_url: Optional[str] = None
    country: Optional[str] = Field(None, max_length=100)
    website: Optional[str] = Field(None, max_length=500)
    stock_code: Optional[str] = Field(None, max_length=50)
    founded_year: Optional[int] = None
    description: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None


class ManufacturerResponse(ManufacturerBase):
    """厂商响应"""
    id: UUID
    swot: Optional[Dict[str, Any]] = None
    score_tech: Optional[float] = None
    score_ecosystem: Optional[float] = None
    score_supply: Optional[float] = None
    score_market: Optional[float] = None
    score_total: Optional[float] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ManufacturerListResponse(BaseModel):
    """厂商列表响应"""
    items: List[ManufacturerResponse]
    total: int
    page: int
    page_size: int
