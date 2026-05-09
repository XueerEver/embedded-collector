"""Neo4j 图谱同步服务 — 实体关系写入与查询 (BE-02)

功能：
1. 创建/管理节点约束和索引
2. 将厂商、产品、资讯、学习资源的实体关系写入图谱
3. 提供常见图谱查询方法
"""

import logging
from typing import Any, Dict, List, Optional

from neo4j import AsyncDriver, AsyncGraphDatabase

from app.core.config import settings

logger = logging.getLogger(__name__)


class GraphSyncService:
    """Neo4j 图谱同步服务"""

    def __init__(self):
        self.driver: Optional[AsyncDriver] = None

    async def _get_driver(self) -> AsyncDriver:
        if self.driver is None:
            self.driver = AsyncGraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD),
            )
        return self.driver

    async def ensure_constraints(self):
        """确保图数据库约束和索引存在（幂等）"""
        driver = await self._get_driver()
        constraints = [
            "CREATE CONSTRAINT IF NOT EXISTS FOR (m:Manufacturer) REQUIRE m.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (p:Product) REQUIRE p.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (t:Technology) REQUIRE t.name IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (a:Article) REQUIRE a.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (lr:LearningResource) REQUIRE lr.id IS UNIQUE",
        ]
        async with driver.session() as session:
            for cypher in constraints:
                await session.run(cypher)
        logger.info("Neo4j 约束已确保创建")

    async def upsert_manufacturer(self, mfr_data: Dict[str, Any]):
        """创建或更新厂商节点"""
        driver = await self._get_driver()
        async with driver.session() as session:
            await session.run(
                """
                MERGE (m:Manufacturer {id: $id})
                SET m.name = $name,
                    m.short_name = $short_name
                """,
                id=str(mfr_data["id"]),
                name=mfr_data.get("name", ""),
                short_name=mfr_data.get("short_name", ""),
            )

    async def upsert_product(self, prod_data: Dict[str, Any]):
        """创建或更新产品节点，并建立与厂商的关系"""
        driver = await self._get_driver()
        async with driver.session() as session:
            await session.run(
                """
                MERGE (p:Product {id: $id})
                SET p.name = $name,
                    p.series = $series
                WITH p
                MATCH (m:Manufacturer {id: $manufacturer_id})
                MERGE (m)-[:PRODUCES]->(p)
                """,
                id=str(prod_data["id"]),
                name=prod_data.get("name", ""),
                series=prod_data.get("series", ""),
                manufacturer_id=str(prod_data.get("manufacturer_id", "")),
            )

    async def create_article_mentions(
        self, article_id: str, manufacturer_ids: List[str], product_ids: List[str]
    ):
        """创建文章与厂商/产品的提及关系"""
        if not manufacturer_ids and not product_ids:
            return

        driver = await self._get_driver()
        async with driver.session() as session:
            # 确保文章节点存在
            await session.run(
                "MERGE (a:Article {id: $id})",
                id=article_id,
            )
            # 创建关系
            for mfr_id in manufacturer_ids:
                await session.run(
                    """
                    MATCH (a:Article {id: $article_id})
                    MATCH (m:Manufacturer {id: $mfr_id})
                    MERGE (a)-[:MENTIONS_MFR]->(m)
                    """,
                    article_id=article_id,
                    mfr_id=mfr_id,
                )
            for prod_id in product_ids:
                await session.run(
                    """
                    MATCH (a:Article {id: $article_id})
                    MATCH (p:Product {id: $prod_id})
                    MERGE (a)-[:MENTIONS_PROD]->(p)
                    """,
                    article_id=article_id,
                    prod_id=prod_id,
                )

    async def create_technology_node(self, tech_name: str):
        """创建技术关键词节点"""
        driver = await self._get_driver()
        async with driver.session() as session:
            await session.run(
                "MERGE (t:Technology {name: $name})",
                name=tech_name,
            )

    async def get_manufacturer_products(self, short_name: str) -> List[Dict]:
        """查询某厂商的所有产品"""
        driver = await self._get_driver()
        async with driver.session() as session:
            result = await session.run(
                """
                MATCH (m:Manufacturer {short_name: $short_name})-[:PRODUCES]->(p:Product)
                RETURN p.name, p.series
                """,
                short_name=short_name,
            )
            return [record.data() async for record in result]

    async def get_products_using_tech(self, tech_name: str) -> List[Dict]:
        """查询使用了某技术的所有产品"""
        driver = await self._get_driver()
        async with driver.session() as session:
            result = await session.run(
                """
                MATCH (p:Product)-[:USES_TECH]->(t:Technology {name: $tech_name})
                RETURN p.name
                """,
                tech_name=tech_name,
            )
            return [record.data() async for record in result]

    async def close(self):
        """关闭连接"""
        if self.driver:
            await self.driver.close()
            self.driver = None


# 全局单例
graph_service = GraphSyncService()
