"""通用 HTML 解析基类 Spider — 提供 XPath/CSS 选择器和结构化字段映射 (DC-01)"""

import hashlib
import logging
from datetime import datetime
from typing import Any, Dict, Optional

import scrapy
from scrapy.http import Response

from collector.items import ArticleItem

logger = logging.getLogger(__name__)


class BaseSpider(scrapy.Spider):
    """HTML 爬虫基类

    子类可通过配置 xpath_rules / css_rules 字典来声明字段与页面选择器的映射关系，
    无需重复编写解析逻辑。

    使用示例:
        class MySpider(BaseSpider):
            name = "my_spider"
            start_urls = ["https://example.com/news"]
            xpath_rules = {
                "title": '//h1[@class="title"]/text()',
                "published_at": '//time/@datetime',
            }
    """

    name: str = "base"
    source: str = ""  # 来源站点名称（子类必须覆盖）
    source_type: str = "news"  # news / video / tutorial / blog / github
    language: str = "zh-CN"
    xpath_rules: Dict[str, str] = {}
    css_rules: Dict[str, str] = {}
    default_tags: list = []

    def parse(self, response: Response, **kwargs):
        """默认解析入口 — 子类可覆盖"""
        yield from self.parse_article(response)

    def parse_article(self, response: Response) -> ArticleItem:
        """从响应中提取文章信息，生成 ArticleItem"""
        raw_html = response.text

        item = ArticleItem(
            title=self._extract_field(response, "title", default=""),
            summary=self._extract_field(response, "summary", default=None),
            content_snippet=self._extract_text_snippet(raw_html, max_chars=1000),
            url=response.url,
            source=self.source,
            source_type=self.source_type,
            author=self._extract_field(response, "author", default=None),
            published_at=self._parse_datetime(
                self._extract_field(response, "published_at", default=None)
            ),
            tags=self._extract_tags(response),
            language=self.language,
            raw_html_hash=hashlib.sha256(raw_html.encode("utf-8")).hexdigest(),
        )
        yield item

    def _extract_field(self, response: Response, field_name: str, default: Any = None) -> Any:
        """根据规则提取单个字段 — 优先 XPath，其次 CSS"""
        if field_name in self.xpath_rules:
            result = response.xpath(self.xpath_rules[field_name]).get()
            if result:
                return result.strip()
        if field_name in self.css_rules:
            result = response.css(self.css_rules[field_name]).get()
            if result:
                return result.strip()
        return default

    def _extract_text_snippet(self, html: str, max_chars: int = 1000) -> str:
        """从 HTML 中提取纯文本片段"""
        from lxml import html as lxml_html

        try:
            tree = lxml_html.fromstring(html)
            # 去除 script / style 标签
            for tag in tree.xpath("//script | //style | //nav | //footer | //header"):
                tag.getparent().remove(tag) if tag.getparent() is not None else None
            text = tree.xpath("string(//body)")
            if text:
                text = " ".join(text.split())
                return text[:max_chars] + ("..." if len(text) > max_chars else "")
        except Exception:
            pass
        return ""

    def _extract_tags(self, response: Response) -> list:
        """提取标签 — 合并默认标签与页面标签"""
        tags = list(self.default_tags)
        raw_tags = self._extract_field(response, "tags", default="")
        if isinstance(raw_tags, str) and raw_tags:
            tags.extend([t.strip() for t in raw_tags.split(",") if t.strip()])
        return tags

    def _parse_datetime(self, value: Optional[str]) -> Optional[datetime]:
        """尝试将字符串解析为 datetime"""
        if not value:
            return None
        formats = [
            "%Y-%m-%dT%H:%M:%S%z",
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d",
            "%b %d, %Y",
            "%B %d, %Y",
        ]
        for fmt in formats:
            try:
                return datetime.strptime(value.strip(), fmt)
            except ValueError:
                continue
        return None
