"""兆易创新 (GigaDevice) GD32 Spider — 采集官网新闻与产品动态"""

import scrapy
from collector.spiders.base_spider import BaseSpider
from collector.items import ArticleItem


class GD32ListSpider(scrapy.Spider):
    """GD32 首页列表 Spider — 提取文章链接并分发给详情页 Spider"""

    name = "gd32"
    start_urls = ["https://www.gd32mcu.com/"]

    def parse(self, response):
        """从首页提取详情页链接"""
        links = response.xpath('//a[contains(@href, "/cn/detail/")]/@href').getall()
        for href in set(links):
            full_url = response.urljoin(href)
            yield scrapy.Request(
                full_url,
                callback=self.parse_detail,
            )

    def parse_detail(self, response):
        """解析文章详情页"""
        from lxml import html as lxml_html
        import re

        # 标题
        title = response.xpath('//h1/text()').get()
        if not title:
            title = response.xpath('//title/text()').get()
        title = (title or "").strip()

        # 发布日期
        date_text = response.xpath(
            '//span[contains(text(),"发布日期")]/text() | '
            '//div[contains(text(),"发布日期")]/text() | '
            '//p[contains(text(),"发布日期")]/text()'
        ).get()
        if not date_text:
            date_result = response.xpath('//div[contains(@class,"date") or contains(@class,"time")]/text()').get()
            date_text = date_result

        # 提取完整的 HTML 内容
        content_html = response.xpath(
            '//article | //div[contains(@class,"content")] | //div[contains(@class,"article-body")]'
        ).get()
        if not content_html:
            content_html = response.text

        # 纯文本摘要
        try:
            tree = lxml_html.fromstring(content_html)
            for tag in tree.xpath("//script | //style | //nav | //footer"):
                tag.getparent().remove(tag) if tag.getparent() is not None else None
            summary = tree.text_content().strip()[:200]
        except Exception:
            summary = ""

        # 正文片段
        try:
            tree = lxml_html.fromstring(content_html)
            for tag in tree.xpath("//script | //style | //nav | //footer"):
                tag.getparent().remove(tag) if tag.getparent() is not None else None
            content_snippet = " ".join(tree.text_content().split())[:1000]
        except Exception:
            content_snippet = ""

        item = ArticleItem(
            title=title,
            summary=summary,
            content_snippet=content_snippet,
            url=response.url,
            source="GD32MCU官网",
            source_type="news",
            author="GigaDevice",
            tags=["兆易创新", "GD32", "MCU", "ARM", "Cortex-M"],
            language="zh-CN",
        )
        yield item
