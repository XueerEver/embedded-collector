"""意法半导体 (STMicroelectronics) Spider — 采集官网新闻"""

from collector.spiders.base_spider import BaseSpider


class STSpider(BaseSpider):
    """ST 官网新闻 & 产品页采集"""

    name = "st"
    source = "ST官网"
    source_type = "news"
    language = "en"
    default_tags = ["意法半导体", "ST", "MCU"]

    start_urls = [
        "https://www.st.com/content/st_com/en/about/media-center/press-item.html/t-news.html",
    ]

    xpath_rules = {
        "title": '//h1[contains(@class, "title")]/text() | //meta[@property="og:title"]/@content',
        "published_at": '//time/@datetime | //meta[@name="date"]/@content',
        "author": '//meta[@name="author"]/@content',
    }
