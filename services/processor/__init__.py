"""嵌入式厂商信息采集与分析平台 - 数据处理服务"""

import os

from celery import Celery

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

app = Celery("processor", broker=REDIS_URL, backend=REDIS_URL)

app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Shanghai",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=1800,
    task_soft_time_limit=1500,
)


@app.task(bind=True)
def health_check(self) -> dict:
    """数据处理服务健康检查"""
    return {"status": "ok", "service": "processor"}
