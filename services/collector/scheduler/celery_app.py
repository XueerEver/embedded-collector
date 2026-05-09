"""采集调度服务 — Celery 应用配置"""

import os
import sys

# 确保 /app 在工作路径中（Celery fork 后可能丢失）
_app_dir = os.path.abspath(os.path.dirname(__file__) + "/..")
if _app_dir not in sys.path:
    sys.path.insert(0, _app_dir)

from celery import Celery
from celery.schedules import crontab

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

app = Celery(
    "collector",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["scheduler.tasks"],
)

app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Shanghai",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=600,  # 单任务最长 10 分钟
    task_soft_time_limit=540,
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=200,
    broker_connection_retry_on_startup=True,  # Celery 6.0 兼容
)

# 定时任务调度配置
app.conf.beat_schedule = {
    # 每天凌晨 3 点采集 ST 新闻
    "st-daily": {
        "task": "scheduler.tasks.run_spider",
        "schedule": crontab(hour=3, minute=0),
        "args": ("st",),
    },
    # 每 6 小时采集乐鑫新闻
    "espressif-every-6h": {
        "task": "scheduler.tasks.run_spider",
        "schedule": crontab(hour="*/6", minute=0),
        "args": ("espressif",),
    },
    # 每 6 小时采集 GD32 新闻
    "gd32-every-6h": {
        "task": "scheduler.tasks.run_spider",
        "schedule": crontab(hour="*/6", minute=15),
        "args": ("gd32",),
    },
}

app.autodiscover_tasks(["scheduler.tasks"])
