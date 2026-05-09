"""采集调度服务 — 任务管理 API 入口 (DC-03)"""

import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session, sessionmaker

import sys
import os

# 确保 API 服务的模型可导入（通过 volume 挂载到 /api_app）
sys.path.insert(0, "/api_app")

from app.models.collection_task import CollectionTask
from app.models.collection_log import CollectionLog

# 数据库连接
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "postgres")
POSTGRES_USER = os.getenv("POSTGRES_USER", "ec_admin")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "ec_pass_2024")
POSTGRES_DB = os.getenv("POSTGRES_DB", "embedded_collector")
DATABASE_URL_SYNC = os.getenv(
    "DATABASE_URL_SYNC",
    f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:5432/{POSTGRES_DB}",
)

engine = create_engine(DATABASE_URL_SYNC, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

# FastAPI 应用
app = FastAPI(
    title="嵌入式厂商信息采集调度 API",
    version="0.1.0",
    docs_url="/docs",
)


class TaskCreateRequest(BaseModel):
    """创建采集任务请求"""
    name: str = Field(..., description="任务名称")
    spider_name: str = Field(..., description="爬虫标识")
    cron_expression: Optional[str] = Field(None, description="Cron 表达式")
    group_name: Optional[str] = Field(None, description="任务分组")


class TaskResponse(BaseModel):
    """采集任务响应"""
    id: uuid.UUID
    name: str
    spider_name: str
    cron_expression: Optional[str]
    is_enabled: bool
    group_name: Optional[str]
    last_run_at: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}


class LogResponse(BaseModel):
    """采集日志响应"""
    id: uuid.UUID
    task_id: uuid.UUID
    started_at: datetime
    finished_at: Optional[datetime]
    duration_ms: Optional[int]
    status: str
    items_collected: int
    error_message: Optional[str]

    model_config = {"from_attributes": True}


def get_db():
    """获取数据库会话（同步）"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/health")
def health():
    """健康检查"""
    return {"status": "ok", "service": "collector"}


@app.get("/api/v1/tasks")
def list_tasks(
    enabled_only: bool = Query(False, description="仅显示启用的任务"),
    group_name: Optional[str] = Query(None, description="按分组筛选"),
    db: Session = Depends(get_db),
) -> list[TaskResponse]:
    """获取采集任务列表"""
    query = select(CollectionTask)
    if enabled_only:
        query = query.where(CollectionTask.is_enabled == True)
    if group_name:
        query = query.where(CollectionTask.group_name == group_name)
    query = query.order_by(CollectionTask.name)
    result = db.execute(query)
    tasks = result.scalars().all()
    return [TaskResponse.model_validate(t) for t in tasks]


@app.post("/api/v1/tasks", status_code=201)
def create_task(body: TaskCreateRequest, db: Session = Depends(get_db)) -> TaskResponse:
    """创建采集任务"""
    task = CollectionTask(**body.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return TaskResponse.model_validate(task)


@app.post("/api/v1/tasks/{task_id}/trigger")
def trigger_task(task_id: uuid.UUID, db: Session = Depends(get_db)):
    """手动触发采集任务"""
    task = db.execute(
        select(CollectionTask).where(CollectionTask.id == task_id)
    ).scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    from scheduler.tasks import run_spider
    result = run_spider.delay(task.spider_name)
    return {"message": "任务已触发", "task_id": str(task_id), "celery_task_id": result.id}


@app.post("/api/v1/tasks/{task_id}/toggle")
def toggle_task(task_id: uuid.UUID, db: Session = Depends(get_db)):
    """启用/禁用采集任务"""
    task = db.execute(
        select(CollectionTask).where(CollectionTask.id == task_id)
    ).scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    task.is_enabled = not task.is_enabled
    db.commit()
    return {"message": "任务状态已切换", "task_id": str(task_id), "is_enabled": task.is_enabled}


@app.get("/api/v1/tasks/{task_id}/logs")
def list_task_logs(
    task_id: uuid.UUID,
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[LogResponse]:
    """获取任务的执行日志"""
    result = db.execute(
        select(CollectionLog)
        .where(CollectionLog.task_id == task_id)
        .order_by(CollectionLog.started_at.desc())
        .limit(limit)
    )
    logs = result.scalars().all()
    return [LogResponse.model_validate(log) for log in logs]
