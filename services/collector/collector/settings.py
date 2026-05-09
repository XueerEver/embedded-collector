"""Scrapy 项目设置 — 反爬虫策略、并发控制、Pipeline 配置"""

import os

BOT_NAME = "embedded_collector"
SPIDER_MODULES = ["collector.spiders"]
NEWSPIDER_MODULE = "collector.spiders"

# === 反爬虫策略 (DC-04) ===
ROBOTSTXT_OBEY = True
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# 下载延迟与并发控制
DOWNLOAD_DELAY = float(os.getenv("COLLECTOR_REQUEST_DELAY_MS", "2000")) / 1000
CONCURRENT_REQUESTS = int(os.getenv("COLLECTOR_CONCURRENT_REQUESTS", "4"))
CONCURRENT_REQUESTS_PER_DOMAIN = 2
CONCURRENT_REQUESTS_PER_IP = 2

# 自动重试 (DC-04)
RETRY_ENABLED = True
RETRY_TIMES = int(os.getenv("COLLECTOR_RETRY_TIMES", "3"))
RETRY_HTTP_CODES = [429, 500, 502, 503, 504, 408]
DOWNLOAD_TIMEOUT = 30

# === Cookie / 中间件 ===
COOKIES_ENABLED = False
TELNETCONSOLE_ENABLED = False

# === Pipeline ===
ITEM_PIPELINES = {
    "collector.pipelines.PostgresPipeline": 300,
}

# === 中间件 ===
DOWNLOADER_MIDDLEWARES = {
    "collector.middlewares.anti_crawl.UserAgentRotationMiddleware": 100,
    "collector.middlewares.anti_crawl.RateLimitMiddleware": 200,
}

# === 日志 ===
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s [%(name)s] %(levelname)s: %(message)s"

# === 扩展 ===
EXTENSIONS = {
    "scrapy.extensions.closespider.CloseSpider": 100,
}
CLOSESPIDER_TIMEOUT = 600  # 单次采集最长 10 分钟
CLOSESPIDER_ITEMCOUNT = 500  # 单次最多 500 条
