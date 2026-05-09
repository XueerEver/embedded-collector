"""国内科技资讯 RSS 采集器 — 嵌入式/IoT 相关中文 RSS 源"""

from collector.spiders.rss_spider import RSSSpider


class CnTechRSSSpider(RSSSpider):
    """国内嵌入式/IoT 科技资讯 RSS 聚合"""

    name = "cn_tech_rss"
    language = "zh-CN"

    feed_configs = [
        # 电子工程专辑 — 嵌入式设计
        {
            "url": "https://www.eet-china.com/rss/mp/44",
            "source": "电子工程专辑",
            "source_type": "news",
        },
        # OFweek 电子工程 — 嵌入式
        {
            "url": "https://www.ofweek.com/rss/feed-cat-1080900.xml",
            "source": "OFweek",
            "source_type": "news",
        },
        # InfoQ 架构 — IoT / 嵌入式
        {
            "url": "https://www.infoq.cn/feed",
            "source": "InfoQ",
            "source_type": "news",
        },
        # 21ic 电子网 — 嵌入式
        {
            "url": "https://www.21ic.com/rss/",
            "source": "21ic",
            "source_type": "news",
        },
    ]
