"""Scrapy Pipeline — 将采集数据写入 PostgreSQL"""

import hashlib
import logging
from datetime import datetime, timezone

from sqlalchemy import select

from collector.items import ArticleItem, ProductItem
from .db import get_sync_session
from .models_import import Article, Manufacturer, Product  # noqa: F401 — 模型注册
from .stats_store import set_stats

logger = logging.getLogger(__name__)


class PostgresPipeline:
    """异步写入 PostgreSQL 的 Pipeline"""

    def __init__(self):
        self.session = None
        self.stats = {"articles": 0, "products": 0, "skipped": 0}

    def open_spider(self, spider):
        """Spider 启动时创建数据库会话"""
        self.session = get_sync_session()
        logger.info("PostgresPipeline 会话已创建")

    def close_spider(self, spider):
        """Spider 关闭时提交并清理"""
        if self.session:
            try:
                self.session.commit()
                logger.info(
                    "采集完成: 文章 %d, 产品 %d, 跳过 %d",
                    self.stats["articles"],
                    self.stats["products"],
                    self.stats["skipped"],
                )
                set_stats(spider.name, self.stats)
            except Exception as e:
                self.session.rollback()
                logger.error("提交失败: %s", e)
            finally:
                self.session.close()

    def process_item(self, item, spider):
        """处理每条 Item — 写入对应数据库表"""
        try:
            if isinstance(item, ArticleItem):
                self._save_article(item)
                self.stats["articles"] += 1
            elif isinstance(item, ProductItem):
                self._save_product(item)
                self.stats["products"] += 1
        except Exception as e:
            logger.error("保存 Item 失败: %s — %s", item.get("title", item.get("name")), e)
            self.stats["skipped"] += 1
        return item

    def _save_article(self, item: ArticleItem):
        """保存或更新文章（按 URL 去重）"""
        url = item.get("url")
        existing = self.session.execute(
            select(Article).where(Article.url == url)
        ).scalar_one_or_none()

        if existing:
            # 更新已有记录
            for field in ["title", "summary", "content_snippet", "tags", "sentiment"]:
                if item.get(field) is not None:
                    setattr(existing, field, item[field])
            existing.updated_at = datetime.now(timezone.utc)
        else:
            # 插入新记录
            article = Article(
                title=item.get("title", ""),
                summary=item.get("summary"),
                content_snippet=item.get("content_snippet"),
                url=url,
                source=item.get("source", ""),
                source_type=item.get("source_type", "news"),
                author=item.get("author"),
                published_at=item.get("published_at"),
                tags=item.get("tags", []),
                sentiment=item.get("sentiment"),
                language=item.get("language", "zh-CN"),
                like_count=item.get("like_count", 0),
                comment_count=item.get("comment_count", 0),
                raw_html_hash=item.get("raw_html_hash"),
            )
            self.session.add(article)

    def _save_product(self, item: ProductItem):
        """保存或更新产品（按名称去重）"""
        name = item.get("name")
        existing = self.session.execute(
            select(Product).where(Product.name == name)
        ).scalar_one_or_none()

        if existing:
            for field in ["series", "category", "status", "description", "specs",
                          "datasheet_url", "reference_manual_url"]:
                if item.get(field) is not None:
                    setattr(existing, field, item[field])
            existing.updated_at = datetime.now(timezone.utc)
        else:
            # 查找厂商
            mfr_name = item.get("manufacturer_short_name")
            mfr = None
            if mfr_name:
                mfr = self.session.execute(
                    select(Manufacturer).where(
                        Manufacturer.short_name == mfr_name
                    )
                ).scalar_one_or_none()

            product = Product(
                manufacturer_id=mfr.id if mfr else None,
                name=name,
                series=item.get("series"),
                category=item.get("category"),
                status=item.get("status", "active"),
                description=item.get("description"),
                specs=item.get("specs", {}),
                datasheet_url=item.get("datasheet_url"),
                reference_manual_url=item.get("reference_manual_url"),
            )
            self.session.add(product)

        self.session.flush()
