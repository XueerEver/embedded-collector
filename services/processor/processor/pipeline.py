"""ETL 管道 — 采集数据 → 清洗 → 抽取 → 消歧 → 打标 → 写入 PG/ES/Neo4j (DP-01/02/04)"""

import logging
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


class ETLPipeline:
    """数据处理 ETL 管道

    输入：原始文章数据（标题、HTML/文本、URL 等）
    输出：结构化数据写入 PostgreSQL，同步到 ES 和 Neo4j
    """

    def __init__(self):
        from processor.cleaner import HTMLCleaner
        from processor.extractor import RuleExtractor
        from processor.tagger import AutoTagger
        from processor.entity_resolver import EntityResolver

        self.cleaner = HTMLCleaner
        self.extractor = RuleExtractor
        self.tagger = AutoTagger
        self.resolver = EntityResolver

        # 厂商简称列表（从种子数据同步）
        self.known_manufacturers = [
            "ST", "TI", "NXP", "Renesas", "Microchip",
            "Infineon", "Espressif", "Nordic", "Xilinx", "SiliconLabs",
        ]

    def process_article(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理单篇文章，完成完整的 ETL 流程

        Args:
            raw_data: 原始文章数据
                {
                    "title": str,
                    "html": Optional[str],
                    "text": Optional[str],
                    "url": str,
                    "source": str,
                    "source_type": str,
                    ...
                }

        Returns:
            处理后的结构化数据
        """
        title = raw_data.get("title", "")
        html = raw_data.get("html", "")
        text = raw_data.get("text", "")

        # Step 1: HTML 清洗
        if html and not text:
            text = self.cleaner.clean(html, raw_data.get("url", ""))
            logger.debug("HTML 清洗完成，文本长度: %d", len(text))

        # Step 2: 信息抽取
        extracted = self.extractor.extract_text_info(
            f"{title} {text[:2000]}",
            known_manufacturers=self.known_manufacturers,
        )
        logger.debug(
            "抽取完成: 厂商=%s 产品=%s 技术=%s",
            extracted["manufacturers"], extracted["products"], extracted["technologies"],
        )

        # Step 3: 实体消歧
        resolved = self.resolver.resolve_entities(f"{title} {text[:2000]}")

        # Step 4: 自动打标
        tags = self.tagger.auto_tag(title=title, content=text[:1000])

        # Step 5: 构建结果
        result = {
            "title": title,
            "content_snippet": text[:1000] if text else "",
            "text_cleaned": text[:5000] if text else "",
            "entities": {
                "manufacturers": list(
                    set(extracted["manufacturers"] + resolved["manufacturers"])
                ),
                "products": extracted["products"],
                "technologies": list(
                    set(extracted["technologies"] + resolved.get("technologies", []))
                ),
            },
            "tags": self.tagger.merge_tags(tags),
            "tech_tags": tags.get("tech_tags", []),
            "biz_tags": tags.get("biz_tags", []),
            "specs": extracted.get("specs", {}),
        }

        logger.info("ETL 完成: %s → 标签=%s", title[:40], result["tags"])
        return result

    def process_batch(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """批量处理文章"""
        results = []
        for article in articles:
            try:
                result = self.process_article(article)
                result["original_url"] = article.get("url", "")
                result["original_source"] = article.get("source", "")
                results.append(result)
            except Exception as e:
                logger.error("ETL 处理失败 [%s]: %s", article.get("url", ""), e)
        return results


# 全局单例
pipeline = ETLPipeline()
