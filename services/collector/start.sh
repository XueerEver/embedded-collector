#!/bin/bash
# 采集服务启动脚本 — 同时启动 FastAPI + Celery Worker
# 替换 Dockerfile 中的单进程 CMD

echo "=== 启动 Celery Worker ==="
cd /app
celery -A scheduler.celery_app worker -n collector-worker --loglevel=info --concurrency=2 &

echo "=== 启动 FastAPI ==="
exec uvicorn main:app --host 0.0.0.0 --port 8001 --reload
