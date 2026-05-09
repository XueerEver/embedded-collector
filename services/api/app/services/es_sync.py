"""Elasticsearch 索引管理与同步服务 (BE-02 / DC-01)

功能：
1. 创建/管理 Article 和 Product 索引（标准分词，P1 阶段可升级 IK 中文分词）
2. 将 PostgreSQL 中的文章/产品数据同步到 ES
3. 提供全文搜索辅助方法
"""

import logging
from typing import Any, Dict, List, Optional

from elasticsearch import AsyncElasticsearch

from app.core.config import settings

logger = logging.getLogger(__name__)

# === 索引定义 ===

ARTICLE_INDEX = "articles_index"
PRODUCT_INDEX = "products_index"

# Article 索引映射（使用 standard 分词器，P1 阶段可升级为 IK 中文分词）
ARTICLE_INDEX_MAPPING = {
    "settings": {
        "number_of_shards": 1,
        "number_of_replicas": 0,
        "analysis": {
            "analyzer": {
                "default": {
                    "type": "standard",
                }
            }
        },
    },
    "mappings": {
        "properties": {
            "id": {"type": "keyword"},
            "title": {"type": "text"},
            "summary": {"type": "text"},
            "content_snippet": {"type": "text"},
            "url": {"type": "keyword"},
            "source": {"type": "keyword"},
            "source_type": {"type": "keyword"},
            "author": {"type": "keyword"},
            "published_at": {"type": "date"},
            "tags": {"type": "keyword"},
            "sentiment": {"type": "keyword"},
            "manufacturer_ids": {"type": "keyword"},
            "product_ids": {"type": "keyword"},
            "language": {"type": "keyword"},
            "like_count": {"type": "integer"},
        }
    },
}

# Product 索引映射
PRODUCT_INDEX_MAPPING = {
    "settings": {
        "number_of_shards": 1,
        "number_of_replicas": 0,
    },
    "mappings": {
        "properties": {
            "id": {"type": "keyword"},
            "name": {
                "type": "text",
                "fields": {"raw": {"type": "keyword"}},
            },
            "series": {"type": "keyword"},
            "category": {"type": "keyword"},
            "status": {"type": "keyword"},
            "manufacturer_id": {"type": "keyword"},
            "manufacturer_name": {"type": "keyword"},
            "description": {"type": "text"},
            "specs": {"type": "nested"},
            "document_richness_grade": {"type": "keyword"},
            "document_richness_score": {"type": "integer"},
        }
    },
}


class ESSyncService:
    """Elasticsearch 同步服务"""

    def __init__(self):
        self.client: Optional[AsyncElasticsearch] = None

    async def _get_client(self) -> AsyncElasticsearch:
        if self.client is None:
            self.client = AsyncElasticsearch(settings.ELASTICSEARCH_URL)
        return self.client

    async def ensure_indices(self) -> Dict[str, bool]:
        """确保索引存在（幂等）"""
        client = await self._get_client()
        results = {}

        indices = {
            ARTICLE_INDEX: ARTICLE_INDEX_MAPPING,
            PRODUCT_INDEX: PRODUCT_INDEX_MAPPING,
        }

        for index_name, mapping in indices.items():
            exists = await client.indices.exists(index=index_name)
            if not exists:
                await client.indices.create(index=index_name, body=mapping)
                results[index_name] = True
                logger.info("ES 索引已创建: %s", index_name)
            else:
                results[index_name] = False
                logger.debug("ES 索引已存在: %s", index_name)

        return results

    async def index_article(self, article_data: Dict[str, Any]) -> bool:
        """将文章索引到 ES"""
        client = await self._get_client()
        try:
            await client.index(
                index=ARTICLE_INDEX,
                id=str(article_data["id"]),
                document=article_data,
            )
            return True
        except Exception as e:
            logger.error("ES 索引文章失败 [%s]: %s", article_data.get("id"), e)
            return False

    async def index_product(self, product_data: Dict[str, Any]) -> bool:
        """将产品索引到 ES"""
        client = await self._get_client()
        try:
            await client.index(
                index=PRODUCT_INDEX,
                id=str(product_data["id"]),
                document=product_data,
            )
            return True
        except Exception as e:
            logger.error("ES 索引产品失败 [%s]: %s", product_data.get("id"), e)
            return False

    async def search_articles(
        self,
        keyword: str,
        source_type: Optional[str] = None,
        tags: Optional[List[str]] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Dict[str, Any]:
        """全文搜索文章"""
        client = await self._get_client()

        query = {
            "query": {
                "bool": {
                    "must": [
                        {"multi_match": {
                            "query": keyword,
                            "fields": ["title^3", "summary^1.5", "content_snippet"],
                        }},
                    ],
                }
            },
            "from": (page - 1) * page_size,
            "size": page_size,
            "highlight": {
                "fields": {
                    "title": {},
                    "content_snippet": {},
                }
            },
        }

        if source_type:
            query["query"]["bool"]["filter"] = [
                {"term": {"source_type": source_type}}
            ]
        if tags:
            query["query"]["bool"]["filter"] = (
                query["query"]["bool"].get("filter", []) +
                [{"terms": {"tags": tags}}]
            )

        result = await client.search(index=ARTICLE_INDEX, body=query)
        hits = result["hits"]
        return {
            "items": [h["_source"] for h in hits["hits"]],
            "total": hits["total"]["value"],
            "page": page,
            "page_size": page_size,
        }

    async def close(self):
        """关闭连接"""
        if self.client:
            await self.client.close()
            self.client = None


# 全局单例
es_service = ESSyncService()
