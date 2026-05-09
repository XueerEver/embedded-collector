"""Celery 采集任务定义 — 执行 Scrapy Spider 并记录日志 (DC-02/DC-03)"""

import logging
import os
import sys
import time
import uuid
from datetime import datetime, timezone

# 确保 /app 在 Python 工作路径中（Celery fork 后会丢失）
_app_dir = os.path.abspath(os.path.dirname(__file__) + "/..")
if _app_dir not in sys.path:
    sys.path.insert(0, _app_dir)

from celery import shared_task
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings

from scheduler.celery_app import app

logger = logging.getLogger(__name__)


def _get_spider_class(spider_name: str):
    """根据名称动态加载 Spider 类"""
    from collector.spiders.st_spider import STSpider
    from collector.spiders.espressif_spider import EspressifSpider
    from collector.spiders.gd32_spider import GD32ListSpider

    spider_map = {
        "st": STSpider,
        "espressif": EspressifSpider,
        "gd32": GD32ListSpider,
    }
    return spider_map.get(spider_name)


@app.task(bind=True, name="scheduler.tasks.run_spider")
def run_spider(self, spider_name: str, **kwargs):
    """执行指定 Spider 的采集任务

    Args:
        spider_name: Spider 标识名称 (如 "st", "espressif")
        **kwargs: 传递给 Spider 的额外参数
    """
    task_id = self.request.id or str(uuid.uuid4())
    logger.info("采集任务启动: spider=%s task_id=%s", spider_name, task_id)

    spider_cls = _get_spider_class(spider_name)
    if not spider_cls:
        error_msg = f"未找到 Spider: {spider_name}"
        logger.error(error_msg)
        _log_collection_result(spider_name, task_id, "failed", error_msg)
        return {"status": "failed", "error": error_msg}

    start_time = time.time()
    items_count = 0
    status = "success"
    error_msg = None

    try:
        settings = get_project_settings()
        settings.set("SPIDER_NAME", spider_name, priority="spider")

        process = CrawlerProcess(settings)
        process.crawl(spider_cls, **kwargs)
        process.start()

        # 从共享统计存储获取实际采集数量
        from collector.stats_store import get_items_count
        items_count = get_items_count(spider_name)

    except Exception as e:
        status = "failed"
        error_msg = str(e)
        logger.exception("采集任务异常: spider=%s", spider_name)

    duration_ms = int((time.time() - start_time) * 1000)
    logger.info(
        "采集任务完成: spider=%s status=%s items=%d duration_ms=%d",
        spider_name, status, items_count, duration_ms,
    )

    _log_collection_result(spider_name, task_id, status, error_msg, items_count, duration_ms)

    return {
        "status": status,
        "spider": spider_name,
        "items": items_count,
        "duration_ms": duration_ms,
    }


def _log_collection_result(
    spider_name: str,
    task_id: str,
    status: str,
    error_msg: str = None,
    items_count: int = 0,
    duration_ms: int = 0,
):
    """将采集结果记录到 PostgreSQL 的 collection_logs 表（异步）"""
    try:
        run_spider_log.apply_async(
            kwargs={
                "spider_name": spider_name,
                "task_id": task_id,
                "status": status,
                "error_msg": error_msg,
                "items_count": items_count,
                "duration_ms": duration_ms,
            }
        )
    except Exception:
        logger.warning("采集日志写入失败")


@app.task(name="scheduler.tasks.run_spider_log")
def run_spider_log(
    spider_name: str,
    task_id: str,
    status: str,
    error_msg: str = None,
    items_count: int = 0,
    duration_ms: int = 0,
):
    """将采集日志写入数据库"""
    # 通过 volume 挂载加载 API 模型
    import sys
    sys.path.insert(0, "/api_app")

    from collector.db import SessionLocal
    from app.models.collection_log import CollectionLog
    from app.models.collection_task import CollectionTask
    from sqlalchemy import select

    session = SessionLocal()
    try:
        # 查找对应的任务
        task = session.execute(
            select(CollectionTask).where(CollectionTask.spider_name == spider_name)
        ).scalar_one_or_none()

        now = datetime.now(timezone.utc)
        log_entry = CollectionLog(
            task_id=task.id if task else None,
            started_at=now,
            finished_at=now,
            duration_ms=duration_ms,
            status=status,
            items_collected=items_count,
            error_message=error_msg,
        )
        session.add(log_entry)

        # 更新任务的最后执行时间
        if task:
            task.last_run_at = now

        session.commit()
    except Exception as e:
        session.rollback()
        logger.error("写入采集日志失败: %s", e)
    finally:
        session.close()
