"""Scrapy Item 定义 — 采集结果数据模型"""

import scrapy


class ArticleItem(scrapy.Item):
    """采集到的资讯/文章"""
    title = scrapy.Field()
    summary = scrapy.Field()
    content_snippet = scrapy.Field()
    url = scrapy.Field()
    source = scrapy.Field()
    source_type = scrapy.Field()
    author = scrapy.Field()
    published_at = scrapy.Field()
    tags = scrapy.Field()
    sentiment = scrapy.Field()
    language = scrapy.Field()
    like_count = scrapy.Field()
    comment_count = scrapy.Field()
    raw_html_hash = scrapy.Field()


class ProductItem(scrapy.Item):
    """采集到的产品信息"""
    manufacturer_short_name = scrapy.Field()
    name = scrapy.Field()
    series = scrapy.Field()
    category = scrapy.Field()
    status = scrapy.Field()
    description = scrapy.Field()
    specs = scrapy.Field()
    datasheet_url = scrapy.Field()
    reference_manual_url = scrapy.Field()
