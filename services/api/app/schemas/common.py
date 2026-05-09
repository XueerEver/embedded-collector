"""通用 Schema — 分页、响应包装等"""

from typing import Any, Dict, Generic, Optional, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class PaginationParams(BaseModel):
    """分页查询参数"""
    page: int = 1
    page_size: int = 20


class APIResponse(BaseModel, Generic[T]):
    """统一 API 响应包装"""
    code: int = 0
    message: str = "success"
    data: Optional[T] = None
