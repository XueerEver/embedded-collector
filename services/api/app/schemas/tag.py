"""标签 Pydantic Schema"""

from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class TagResponse(BaseModel):
    """标签响应"""

    id: UUID
    name: str
    category: str
    description: Optional[str] = None
    color: Optional[str] = None

    model_config = {"from_attributes": True}
