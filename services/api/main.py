"""嵌入式厂商信息采集与分析平台 - API 服务入口"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_v1_router
from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理 — 启动/关闭时执行"""
    # 启动时：初始化 ES 索引和 Neo4j 约束
    try:
        from app.services.es_sync import es_service
        await es_service.ensure_indices()
    except Exception:
        pass  # ES 不可用时不影响启动

    try:
        from app.services.graph_sync import graph_service
        await graph_service.ensure_constraints()
    except Exception:
        pass  # Neo4j 不可用时不影响启动

    yield

    # 关闭时
    from app.core.database import engine
    await engine.dispose()
    try:
        await es_service.close()
        await graph_service.close()
    except Exception:
        pass


app = FastAPI(
    title="嵌入式厂商信息采集与分析平台 API",
    description="提供厂商、产品、资讯的查询与管理接口",
    version="0.1.0",
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc",
    openapi_url="/api/v1/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册 v1 路由
app.include_router(api_v1_router)


@app.get("/api/v1/health")
async def health_check():
    """健康检查接口"""
    return {"status": "ok", "service": "api", "version": settings.APP_VERSION}
