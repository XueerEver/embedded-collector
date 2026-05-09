"""数据处理 Celery 任务 — 异步执行 ETL 管道"""

import logging

from processor.celery_app import app

logger = logging.getLogger(__name__)


@app.task(bind=True, name="processor.tasks.process_article")
def process_article(self, article_data: dict):
    """处理单篇文章（异步）

    Args:
        article_data: 文章原始数据字典
    """
    from processor.pipeline import pipeline

    try:
        result = pipeline.process_article(article_data)
        logger.info("文章处理完成: %s", article_data.get("title", "")[:50])
        return {"status": "success", "result": result}
    except Exception as e:
        logger.exception("文章处理失败")
        return {"status": "failed", "error": str(e)}


@app.task(bind=True, name="processor.tasks.process_batch")
def process_batch(self, articles: list):
    """批量处理文章（异步）

    Args:
        articles: 文章列表，每个元素是文章原始数据字典
    """
    from processor.pipeline import pipeline

    results = pipeline.process_batch(articles)
    success_count = sum(1 for r in results if "tags" in r)
    logger.info("批量处理完成: %d/%d 成功", success_count, len(articles))
    return {"status": "success", "processed": success_count, "total": len(articles)}


@app.task(name="processor.tasks.sync_to_es")
def sync_to_es(article_id: str):
    """将处理完成的文章同步到 Elasticsearch（异步）"""
    logger.info("ES 同步任务: article_id=%s", article_id)
    # P1 阶段实现具体逻辑
    return {"status": "ok", "article_id": article_id}


@app.task(name="processor.tasks.sync_to_neo4j")
def sync_to_neo4j(article_id: str):
    """将处理完成的文章关系同步到 Neo4j（异步）"""
    logger.info("Neo4j 同步任务: article_id=%s", article_id)
    # P1 阶段实现具体逻辑
    return {"status": "ok", "article_id": article_id}
