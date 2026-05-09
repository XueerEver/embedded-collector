"""共享采集统计存储 — Pipeline 写入，Celery Task 读取"""
_stats: dict[str, dict[str, int]] = {}


def set_stats(spider_name: str, stats: dict[str, int]) -> None:
    """Pipeline 关闭时写入统计"""
    _stats[spider_name] = stats.copy()


def get_items_count(spider_name: str) -> int:
    """获取某个 spider 采集的文章数"""
    return _stats.get(spider_name, {}).get("articles", 0)
