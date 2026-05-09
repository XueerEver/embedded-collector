"""RSS/Atom 通用采集器 — 支持配置化的订阅源抓取 (DC-01)"""

import logging
from datetime import datetime, timezone

import feedparser
import scrapy

from collector.items import ArticleItem

logger = logging.getLogger(__name__)


class RSSSpider(scrapy.Spider):
    """通用 RSS/Atom 采集器

    通过 feed_urls 类变量配置要采集的 RSS 源列表。
    每个源可指定 source 名称和 source_type。

    使用示例:
        class EETimesRSS(RSSSpider):
            name = "eetimes_rss"
            feed_configs = [
                {"url": "https://www.eetimes.com/feed/", "source": "EETimes", "source_type": "news"},
            ]
    """

    name = "rss_generic"
    feed_configs: list = []
    language: str = "en"

    def start_requests(self):
        for config in self.feed_configs:
            yield scrapy.Request(
                url=config["url"],
                callback=self.parse_feed,
                meta={
                    "source": config.get("source", self.name),
                    "source_type": config.get("source_type", "news"),
                },
            )

    def parse_feed(self, response):
        """解析 RSS/Atom 源，将每篇文章转换为 ArticleItem"""
        feed = feedparser.parse(response.text)
        source = response.meta["source"]
        source_type = response.meta["source_type"]

        if feed.bozo:
            logger.warning("RSS 解析警告 (%s): %s", response.url, feed.bozo_exception)

        for entry in feed.entries:
            published_at = None
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                published_at = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
            elif hasattr(entry, "updated_parsed") and entry.updated_parsed:
                published_at = datetime(*entry.updated_parsed[:6], tzinfo=timezone.utc)

            # 提取标签
            tags = []
            if hasattr(entry, "tags"):
                tags = [t.term for t in entry.tags if hasattr(t, "term")]

            # 提取摘要
            summary = entry.get("summary", entry.get("description", ""))
            from lxml import html as lxml_html
            try:
                tree = lxml_html.fromstring(summary)
                summary = tree.text_content().strip()[:200]
            except Exception:
                pass

            item = ArticleItem(
                title=entry.get("title", ""),
                summary=summary,
                content_snippet=entry.get("summary", entry.get("description", ""))[:1000],
                url=entry.get("link", ""),
                source=source,
                source_type=source_type,
                author=entry.get("author", ""),
                published_at=published_at,
                tags=tags,
                sentiment=None,
                language=self.language,
            )
            yield item
