"""资料丰富度自动评分引擎 (ARI-01/02)

评分流程：
1. 从数据库加载评分权重配置
2. 遍历所有产品，计算五个维度的原始得分
3. 对各维度进行 Min-Max 归一化（0-100）
4. 计算加权总分并映射等级 S/A/B/C/D
5. 将评分结果写入产品的 document_richness_* 字段
"""

import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.article import Article
from app.models.learning_resource import LearningResource
from app.models.product import Product

logger = logging.getLogger(__name__)

# 权重配置文件路径
WEIGHTS_FILE = Path(__file__).parent.parent.parent / "config" / "scoring_weights.json"

# 默认评分权重（符合 ARI-01 规范）
DEFAULT_WEIGHTS: List[Dict[str, Any]] = [
    {"name": "official_docs", "label": "官方文档", "weight": 30,
     "description": "PDF链接数、数据手册(超800页单独加分)、应用笔记数、勘误表存在性、参考手册完备度"},
    {"name": "software_tools", "label": "软件与工具", "weight": 25,
     "description": "驱动库(HAL/LL等)、SDK、配置工具(CubeMX等)、IDE支持包数量"},
    {"name": "reference_designs", "label": "参考设计", "weight": 20,
     "description": "官方开发板数量、开源硬件设计文件(原理图/PCB)、参考方案文档"},
    {"name": "chinese_materials", "label": "中文资料", "weight": 15,
     "description": "对采集到的文档做语言检测，计算中文资料占比"},
    {"name": "community", "label": "社区生态", "weight": 10,
     "description": "FAQ/知识库条目量、官方论坛帖数、问答平均响应时间"},
]


def load_weights() -> List[Dict[str, Any]]:
    """从 JSON 文件加载评分权重，若文件不存在则返回默认值"""
    if WEIGHTS_FILE.exists():
        try:
            with open(WEIGHTS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list) and len(data) == 5:
                return data
        except (json.JSONDecodeError, OSError):
            logger.warning("权重配置文件损坏，使用默认权重")
    return DEFAULT_WEIGHTS


def save_weights(weights: List[Dict[str, Any]]) -> None:
    """持久化评分权重到 JSON 文件"""
    WEIGHTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(WEIGHTS_FILE, "w", encoding="utf-8") as f:
        json.dump(weights, f, ensure_ascii=False, indent=2)


def grade_from_score(score: int) -> str:
    """将百分制分数映射为等级 S/A/B/C/D"""
    if score >= 90:
        return "S"
    elif score >= 75:
        return "A"
    elif score >= 60:
        return "B"
    elif score >= 40:
        return "C"
    else:
        return "D"


async def _count_articles_for_product(
    db: AsyncSession, product_id: str, **filters: Any
) -> int:
    """统计关联某产品的资讯数量，支持可选筛选条件"""
    conditions = [
        Article.entities["products"].contains([product_id])
    ]
    if filters.get("source_type"):
        conditions.append(Article.source_type == filters["source_type"])
    if filters.get("language"):
        conditions.append(Article.language == filters["language"])
    if filters.get("source_types"):
        conditions.append(Article.source_type.in_(filters["source_types"]))
    if filters.get("tags_any"):
        # 任意标签匹配（JSONB 数组包含）
        for tag in filters["tags_any"]:
            conditions.append(Article.tags.contains([tag]))

    query = select(func.count(Article.id)).where(*conditions)
    result = await db.execute(query)
    return result.scalar() or 0


async def _count_resources_for_product(
    db: AsyncSession, product_id: str, **filters: Any
) -> int:
    """统计关联某产品的学习资源数量"""
    conditions = [LearningResource.product_id == product_id]
    if filters.get("resource_type"):
        conditions.append(LearningResource.type == filters["resource_type"])
    if filters.get("platforms"):
        conditions.append(LearningResource.platform.in_(filters["platforms"]))
    if filters.get("learning_steps"):
        conditions.append(LearningResource.learning_path_step.in_(filters["learning_steps"]))

    query = select(func.count(LearningResource.id)).where(*conditions)
    result = await db.execute(query)
    return result.scalar() or 0


async def compute_all_product_scores(db: AsyncSession) -> Dict[str, Any]:
    """遍历全部产品，计算资料丰富度评分并写入数据库

    返回:
        {"updated": 3, "products": [...], "elapsed_ms": 123}
    """
    import time
    start_time = time.monotonic()

    # 1. 加载权重配置
    weights = load_weights()
    weight_map = {w["name"]: w["weight"] for w in weights}

    # 2. 加载所有产品
    result = await db.execute(select(Product).order_by(Product.name))
    products = result.scalars().all()

    if not products:
        logger.warning("没有产品数据，跳过评分")
        return {"updated": 0, "products": [], "elapsed_ms": 0}

    # 3. 计算各产品的五个维度原始得分
    raw_scores: Dict[str, Dict[str, float]] = {}

    for product in products:
        pid = str(product.id)
        raw = await _compute_raw_dimension_scores(db, product)
        raw_scores[pid] = raw

    # 4. Min-Max 归一化
    dimension_names = ["official_docs", "software_tools", "reference_designs",
                       "chinese_materials", "community"]
    normalized = _min_max_normalize(raw_scores, dimension_names)

    # 5. 计算加权总分并写入数据库
    updated_products = []
    for product in products:
        pid = str(product.id)
        dims = normalized[pid]

        # 加权总分
        total = sum(dims[name] * weight_map.get(name, 0) / 100 for name in dimension_names)
        total = round(total)
        grade = grade_from_score(total)

        # 更新产品记录
        product.document_richness_score = total
        product.document_richness_grade = grade
        product.document_richness_detail = {
            name: round(dims[name], 1) for name in dimension_names
        }

        updated_products.append({
            "id": pid,
            "name": product.name,
            "score": total,
            "grade": grade,
            "details": product.document_richness_detail,
        })

    await db.flush()

    elapsed_ms = int((time.monotonic() - start_time) * 1000)
    logger.info(f"评分完成：{len(updated_products)} 个产品，耗时 {elapsed_ms}ms")

    return {
        "updated": len(updated_products),
        "products": updated_products,
        "elapsed_ms": elapsed_ms,
    }


async def _compute_raw_dimension_scores(
    db: AsyncSession, product: Product
) -> Dict[str, float]:
    """计算单个产品的五个维度原始得分（0-100 范围，归一化前）"""
    pid = str(product.id)

    # ── 1. 官方文档 (official_docs) ──
    docs_score = 0.0
    if product.datasheet_url:
        docs_score += 40
    if product.reference_manual_url:
        docs_score += 40
    # 关联的资讯（news/tutorial 类型）加分
    doc_articles = await _count_articles_for_product(db, pid,
        source_types=["news", "tutorial"])
    docs_score += min(20, doc_articles * 5)

    # ── 2. 软件与工具 (software_tools) ──
    sw_score = 0.0
    sw_resources = await _count_resources_for_product(db, pid, resource_type="document")
    sw_score += min(50, sw_resources * 10)
    # 含 SDK/HAL/驱动/IDE 等工具标签的资讯
    tool_tags = ["SDK", "HAL", "驱动", "IDE", "编译器", "调试器", "RTOS"]
    for tag in tool_tags:
        sw_articles = await _count_articles_for_product(db, pid, tags_any=[tag])
        sw_score += min(5, sw_articles * 2)
    sw_score = min(100, sw_score)

    # ── 3. 参考设计 (reference_designs) ──
    ref_score = 0.0
    ref_resources = await _count_resources_for_product(db, pid,
        learning_steps=["综合实战项目", "进阶特性"])
    ref_score += min(50, ref_resources * 25)
    # specs 中包含参考设计相关字段加分
    specs = product.specs or {}
    if any(k in specs for k in ["reference_design_url", "schematic_url", "pcb_layout_url"]):
        ref_score += 50
    ref_score = min(100, ref_score)

    # ── 4. 中文资料 (chinese_materials) ──
    cn_score = 0.0
    total_articles = await _count_articles_for_product(db, pid)
    if total_articles > 0:
        cn_articles = await _count_articles_for_product(db, pid, language="zh-CN")
        cn_score = (cn_articles / total_articles) * 100
    else:
        # 无资讯时，检查学习资源中的中文平台内容
        cn_platforms = await _count_resources_for_product(db, pid,
            platforms=["B站", "CSDN", "知乎"])
        cn_score = min(100, cn_platforms * 20)

    # ── 5. 社区生态 (community) ──
    community_score = 0.0
    # 博客/论坛类资讯
    blog_articles = await _count_articles_for_product(db, pid,
        source_types=["blog", "tutorial"])
    community_score += min(50, blog_articles * 10)
    # 社区平台学习资源
    community_resources = await _count_resources_for_product(db, pid,
        platforms=["B站", "CSDN", "知乎", "YouTube"])
    community_score += min(50, community_resources * 10)
    community_score = min(100, community_score)

    return {
        "official_docs": docs_score,
        "software_tools": sw_score,
        "reference_designs": ref_score,
        "chinese_materials": cn_score,
        "community": community_score,
    }


def _min_max_normalize(
    raw_scores: Dict[str, Dict[str, float]],
    dimension_names: List[str],
) -> Dict[str, Dict[str, float]]:
    """对每个维度的原始得分进行 Min-Max 归一化

    公式: 分项得分 = (原始值 - 同类最小值) / (同类最大值 - 同类最小值) × 100
    若所有产品某维度值相同，则全部给 50 分（中立值）。
    """
    # 收集每个维度的所有值
    dim_values: Dict[str, List[float]] = {name: [] for name in dimension_names}
    for pid, scores in raw_scores.items():
        for name in dimension_names:
            dim_values[name].append(scores.get(name, 0))

    # 计算 min/max
    dim_min_max = {}
    for name in dimension_names:
        vals = dim_values[name]
        if len(vals) <= 1:
            dim_min_max[name] = (0, 1, True)  # 单一产品或全部相同
        else:
            mn, mx = min(vals), max(vals)
            if mx == mn:
                dim_min_max[name] = (mn, mx, True)
            else:
                dim_min_max[name] = (mn, mx, False)

    # 归一化
    normalized: Dict[str, Dict[str, float]] = {}
    for pid, scores in raw_scores.items():
        normalized[pid] = {}
        for name in dimension_names:
            mn, mx, all_same = dim_min_max[name]
            raw = scores.get(name, 0)
            if all_same:
                normalized[pid][name] = 50.0  # 中立值
            else:
                normalized[pid][name] = ((raw - mn) / (mx - mn)) * 100

    return normalized
