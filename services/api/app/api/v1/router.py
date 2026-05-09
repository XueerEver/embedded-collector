"""API v1 路由聚合"""

from fastapi import APIRouter

from app.api.v1.admin import router as admin_router
from app.api.v1.articles import router as articles_router
from app.api.v1.auth import router as auth_router
from app.api.v1.learning_resources import router as learning_resources_router
from app.api.v1.manufacturers import router as manufacturers_router
from app.api.v1.products import router as products_router
from app.api.v1.search import router as search_router
from app.api.v1.tags import router as tags_router

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(admin_router)
api_v1_router.include_router(auth_router)
api_v1_router.include_router(learning_resources_router)
api_v1_router.include_router(manufacturers_router)
api_v1_router.include_router(products_router)
api_v1_router.include_router(articles_router)
api_v1_router.include_router(search_router)
api_v1_router.include_router(tags_router)
