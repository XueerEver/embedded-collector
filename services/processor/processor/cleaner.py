"""HTML 清洗器 — 去除导航/广告/页脚，保留正文结构 (DP-01)"""

import re
from typing import Optional

from lxml import html as lxml_html
from lxml.html import HtmlElement


class HTMLCleaner:
    """HTML 内容清洗器

    移除非正文内容（导航、广告、页脚、脚本、样式等），
    提取结构化的正文文本。
    """

    # 需要移除的标签
    REMOVE_TAGS = {
        "script", "style", "nav", "footer", "header",
        "aside", "form", "iframe", "noscript",
    }

    # 常见的广告/导航 class/id 模式
    BOILERPLATE_PATTERNS = [
        re.compile(r"(nav|menu|sidebar|footer|header|banner|ad|advertisement"
                   r"|widget|comment|popup|modal|cookie|social|share)", re.I),
    ]

    # 正文容器常见的 class/id 模式
    CONTENT_PATTERNS = [
        re.compile(r"(content|article|post|main|body|text|entry|story"
                   r"|detail|news)", re.I),
    ]

    @classmethod
    def clean(cls, html: str, url: str = "") -> str:
        """清洗 HTML，返回纯文本正文

        Args:
            html: 原始 HTML 文本
            url: 来源 URL（用于日志）

        Returns:
            清洗后的纯文本
        """
        try:
            tree = lxml_html.fromstring(html)
        except Exception:
            return cls._simple_strip(html)

        # 1. 移除不相关标签
        cls._remove_tags(tree)

        # 2. 尝试提取正文容器
        body = cls._find_content_container(tree)

        if body is None:
            body = tree

        # 3. 提取纯文本
        text = body.text_content()

        # 4. 清理空白
        text = cls._normalize_whitespace(text)

        return text

    @classmethod
    def _remove_tags(cls, tree: HtmlElement):
        """移除导航、广告等非正文标签"""
        etree = lxml_html.etree

        # 基于标签名移除
        for tag_name in cls.REMOVE_TAGS:
            for element in tree.xpath(f"//{tag_name}"):
                parent = element.getparent()
                if parent is not None:
                    parent.remove(element)

        # 基于 class/id 移除匹配锅炉模式的元素
        for pattern in cls.BOILERPLATE_PATTERNS:
            xpath_expr = (
                f"//*[contains(@class, '{pattern.pattern[5:-5]}')]"
                f"| //*[contains(@id, '{pattern.pattern[5:-5]}')]"
            )
            # 简化：遍历常见锅炉属性
            for element in tree.iter():
                cls_name = (element.get("class") or "").lower()
                elem_id = (element.get("id") or "").lower()
                if pattern.search(cls_name) or pattern.search(elem_id):
                    # 只移除容器标签（非 body），保留内部文本
                    if element.tag not in ("body", "html", "main"):
                        cls._unwrap_element(element)

    @classmethod
    def _find_content_container(cls, tree: HtmlElement) -> Optional[HtmlElement]:
        """尝试定位正文容器"""
        # 按优先级查找
        selectors = [
            "//article", "//main",
            "//div[contains(@class, 'content')]",
            "//div[contains(@class, 'article')]",
            "//div[contains(@class, 'post')]",
            "//div[contains(@class, 'entry')]",
            "//div[contains(@id, 'content')]",
            "//div[contains(@id, 'article')]",
        ]
        for selector in selectors:
            result = tree.xpath(selector)
            if result:
                return result[0]
        return None

    @classmethod
    def _unwrap_element(cls, element: HtmlElement):
        """将元素替换为其子节点（移除包装但保留内容）"""
        parent = element.getparent()
        if parent is not None:
            index = list(parent).index(element)
            for child in reversed(list(element)):
                parent.insert(index, child)
            parent.remove(element)

    @classmethod
    def _normalize_whitespace(cls, text: str) -> str:
        """规范化空白字符"""
        text = re.sub(r"[\t\r\n]+", "\n", text)
        text = re.sub(r" {2,}", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    @classmethod
    def _simple_strip(cls, html: str) -> str:
        """备用方案：简单去除 HTML 标签"""
        clean = re.sub(r"<[^>]+>", " ", html)
        clean = re.sub(r"&[a-z]+;", " ", clean)
        return cls._normalize_whitespace(clean)
