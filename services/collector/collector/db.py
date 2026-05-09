"""采集服务 — 同步数据库连接（Scrapy Pipeline 使用）"""

import os
from urllib.parse import quote_plus

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

# 从环境变量构建数据库 URL
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "postgres")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_USER = os.getenv("POSTGRES_USER", "ec_admin")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "ec_pass_2024")
POSTGRES_DB = os.getenv("POSTGRES_DB", "embedded_collector")

SYNC_DATABASE_URL = os.getenv(
    "DATABASE_URL_SYNC",
    f"postgresql://{POSTGRES_USER}:{quote_plus(POSTGRES_PASSWORD)}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}",
)

engine = create_engine(
    SYNC_DATABASE_URL,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


def get_sync_session() -> Session:
    """获取同步数据库会话"""
    return SessionLocal()
