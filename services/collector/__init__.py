"""嵌入式厂商信息采集与分析平台 - 采集调度服务"""

from celery import Celery
import os

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

app = Celery("collector", broker=REDIS_URL, backend=REDIS_URL)

app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Shanghai",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,
    task_soft_time_limit=3000,
)


@app.task(bind=True)
def health_check(self) -> dict:
    """采集服务健康检查"""
    return {"status": "ok", "service": "collector"}
