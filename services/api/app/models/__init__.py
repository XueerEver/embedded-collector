"""ORM 模型统一导出 — 所有模型必须在此导入以便 Alembic 发现"""

from app.models.base import BaseModel
from app.models.manufacturer import Manufacturer
from app.models.product import Product
from app.models.article import Article
from app.models.learning_resource import LearningResource
from app.models.user import User
from app.models.tag import Tag
from app.models.collection_task import CollectionTask
from app.models.collection_log import CollectionLog
from app.core.database import Base

__all__ = [
    "Base",
    "BaseModel",
    "Manufacturer",
    "Product",
    "Article",
    "LearningResource",
    "User",
    "Tag",
    "CollectionTask",
    "CollectionLog",
]
