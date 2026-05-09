"""乐鑫 (Espressif) Spider — 采集官网新闻 + GitHub Release (DC-01)"""

from collector.spiders.base_spider import BaseSpider


class EspressifSpider(BaseSpider):
    """Espressif 官网新闻 + GitHub 仓库采集"""

    name = "espressif"
    source = "Espressif官网"
    source_type = "news"
    language = "zh-CN"
    default_tags = ["Espressif", "乐鑫", "IoT", "WiFi"]

    start_urls = [
        "https://www.espressif.com/zh-hans/news",
    ]

    xpath_rules = {
        "title": '//h1[contains(@class, "page-title")]/text() | //meta[@property="og:title"]/@content',
        "published_at": '//time/@datetime | //span[contains(@class, "date")]/text()',
    }
