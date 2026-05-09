"""数据处理服务 — API 入口"""

from fastapi import FastAPI

app = FastAPI(
    title="嵌入式厂商数据处理服务 API",
    version="0.1.0",
    docs_url="/docs",
)


@app.get("/health")
def health():
    """健康检查"""
    return {"status": "ok", "service": "processor"}


@app.post("/api/v1/process/article")
def process_article_endpoint(article: dict):
    """提交单篇文章处理任务"""
    from processor.tasks import process_article
    result = process_article.delay(article)
    return {"message": "任务已提交", "task_id": result.id}


@app.post("/api/v1/process/batch")
def process_batch_endpoint(articles: list):
    """提交批量文章处理任务"""
    from processor.tasks import process_batch
    result = process_batch.delay(articles)
    return {"message": "批量任务已提交", "task_id": result.id}
