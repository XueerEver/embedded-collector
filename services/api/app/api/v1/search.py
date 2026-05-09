"""全文搜索 API — Elasticsearch 查询接口 (FE-04)"""

from typing import Optional, List

from fastapi import APIRouter, Query

from app.services.es_sync import es_service

router = APIRouter(prefix="/search", tags=["全文搜索"])


@router.get("")
async def search_articles(
    keyword: str = Query(..., description="搜索关键词"),
    source_type: Optional[str] = Query(None, description="按类型筛选 news/video/tutorial/blog"),
    tags: Optional[str] = Query(None, description="按标签筛选，逗号分隔"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
):
    """全文搜索资讯 — 使用 Elasticsearch"""
    tag_list = [t.strip() for t in tags.split(",")] if tags else None
    try:
        result = await es_service.search_articles(
            keyword=keyword,
            source_type=source_type,
            tags=tag_list,
            page=page,
            page_size=page_size,
        )
        return result
    except Exception as e:
        # ES 不可用时返回空结果
        return {
            "items": [],
            "total": 0,
            "page": page,
            "page_size": page_size,
            "error": str(e),
        }
