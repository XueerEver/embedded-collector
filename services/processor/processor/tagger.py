"""自动分类打标器 — 基于规则+LLM 双通道给资讯打标签 (DP-04)"""

import re
from typing import Any, Dict, List, Optional


class AutoTagger:
    """资讯自动打标器

    双通道策略：
    1. 规则通道：基于关键词字典快速匹配
    2. LLM 通道：对规则匹配不到的复杂语义用大模型补充（P1 阶段启用）
    """

    # 技术标签关键词字典
    TECH_TAG_PATTERNS: Dict[str, List[str]] = {
        "MCU": ["mcu", "microcontroller", "微控制器", "单片机", "cortex-m"],
        "MPU": ["mpu", "microprocessor", "微处理器", "cortex-a", "应用处理器"],
        "RISC-V": ["risc-v", "riscv"],
        "FPGA": ["fpga", "现场可编程门阵列"],
        "RTOS": ["rtos", "freertos", "实时操作系统", "threadx", "zephyr"],
        "WiFi": ["wifi", "wi-fi", "802.11"],
        "BLE": ["ble", "bluetooth low energy", "低功耗蓝牙", "蓝牙5"],
        "Zigbee": ["zigbee", "802.15.4"],
        "IoT": ["iot", "物联网", "internet of things", "智能家居"],
        "MQTT": ["mqtt"],
        "CAN-FD": ["can-fd", "can fd", "can总线"],
        "车规级": ["aec-q100", "automotive", "车规", "车载", "汽车电子"],
        "工业级": ["industrial", "工业", "宽温"],
        "低功耗": ["low power", "低功耗", "ultra-low", "ulp"],
        "安全芯片": ["secure element", "安全芯片", "硬件安全", "trustzone", "hsm"],
        "AI加速": ["npu", "ai加速", "machine learning", "tinyml", "神经网络"],
        "传感器": ["sensor", "mems", "传感器", "imu", "陀螺仪"],
        "嵌入式视觉": ["camera", "isp", "图像", "视觉", "视频"],
    }

    # 商业标签关键词字典
    BIZ_TAG_PATTERNS: Dict[str, List[str]] = {
        "新品发布": ["launch", "announce", "发布", "推出", "上市", "introduce"],
        "融资": ["funding", "融资", "series", "invest", "估值"],
        "停产通知": ["eol", "end of life", "discontinue", "停产", "phase out", "last time buy"],
        "高管变动": ["ceo", "appoint", "任命", "resign", "depart", "join", "executive"],
        "展会活动": ["exhibition", "conference", "webinar", "summit", "展会", "研讨会", "embedded world"],
        "收购": ["acquire", "merger", "acquisition", "收购", "并购", "合并"],
    }

    @classmethod
    def auto_tag(cls, title: str, content: str = "", existing_tags: List[str] = None) -> Dict[str, List[str]]:
        """对资讯进行自动打标

        Args:
            title: 资讯标题
            content: 资讯正文（可选，增强匹配精度）
            existing_tags: 已有标签列表

        Returns:
            {"tech_tags": ["MCU", "WiFi"], "biz_tags": ["新品发布"]}
        """
        text = f"{title} {content[:500] if content else ''}".lower()
        tech_tags = set(existing_tags or [])
        biz_tags = set()

        # 规则通道：关键词匹配
        for tag_name, keywords in cls.TECH_TAG_PATTERNS.items():
            if any(kw in text for kw in keywords):
                tech_tags.add(tag_name)

        for tag_name, keywords in cls.BIZ_TAG_PATTERNS.items():
            if any(kw in text for kw in keywords):
                biz_tags.add(tag_name)

        return {
            "tech_tags": sorted(tech_tags),
            "biz_tags": sorted(biz_tags),
        }

    @classmethod
    def merge_tags(cls, auto_tags: Dict[str, List[str]]) -> List[str]:
        """合并技术和商业标签为统一标签列表"""
        return auto_tags.get("tech_tags", []) + auto_tags.get("biz_tags", [])
