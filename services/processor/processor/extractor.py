"""规则引擎抽取器 — 基于正则/XPath 提取公司名、产品型号、关键参数 (DP-01)"""

import re
from typing import Any, Dict, List, Optional

import jieba


class RuleExtractor:
    """基于规则的信息抽取器

    支持从纯文本中提取：
    - 公司名（基于种子数据厂商列表匹配）
    - 产品型号（如 STM32F407VET6）
    - 关键技术参数（主频、Flash、RAM、封装等）
    """

    # 产品型号正则 — 匹配常见嵌入式芯片型号格式
    PRODUCT_PATTERNS = [
        # STM32 系列: STM32F407VET6
        re.compile(r"STM32\w*\d[\w\d]*", re.I),
        # ESP32 系列: ESP32-S3, ESP32-C3
        re.compile(r"ESP32[-]?[A-Z]?\d*", re.I),
        # NXP LPC/iMX: LPC1768, i.MX RT1060
        re.compile(r"(LPC|i\.MX\s*RT?|Kinetis\s*K)\d[\w\d]*", re.I),
        # TI MSP430/CC: MSP430F5529, CC2540
        re.compile(r"(MSP430|CC|TMS320)\w*\d[\w\d]*", re.I),
        # nRF 系列: nRF52840
        re.compile(r"nRF\d[\w\d]*", re.I),
        # Renesas: RA4M1, RX65N, RL78/G13
        re.compile(r"(RA|RX|RL78|RH850)\d*[\w\d/]*", re.I),
        # Microchip PIC/AVR: PIC32MX250F128B, ATmega328P
        re.compile(r"(PIC\d{2}|ATmega|ATtiny|ATSAM)\w*\d[\w\d]*", re.I),
        # Xilinx Zynq: XC7Z010
        re.compile(r"XC\d[A-Z]\d+", re.I),
        # Infineon XMC: XMC4500
        re.compile(r"XMC\d{4}[A-Z]?", re.I),
    ]

    # 技术参数正则
    SPEC_PATTERNS = {
        "core": re.compile(r"(Cortex[-]?M\d+[+]?|RISC[-]?V|Xtensa|MIPS|ARM\d+[A-Z]?)"),
        "max_freq_mhz": re.compile(r"(\d+)\s*MHz"),
        "flash_kb": re.compile(r"(\d+)\s*(KB|kB)\s*(Flash|闪存)"),
        "ram_kb": re.compile(r"(\d+)\s*(KB|kB)\s*(RAM|SRAM|内存)"),
        "package": re.compile(r"(LQFP\d+|BGA\d+|QFN\d+|WLCSP\d+|TQFP\d+)"),
    }

    @classmethod
    def extract_text_info(cls, text: str, known_manufacturers: List[str] = None) -> Dict[str, Any]:
        """从纯文本中提取结构化信息

        Args:
            text: 待抽取的文本
            known_manufacturers: 已知厂商简称列表（如 ["ST", "TI", "NXP"]）

        Returns:
            抽取结果字典:
            {
                "manufacturers": ["ST", "TI"],
                "products": ["STM32F407", "CC2540"],
                "specs": {"core": "Cortex-M4", "max_freq_mhz": 168},
                "technologies": ["RISC-V", "FreeRTOS", "CAN-FD"]
            }
        """
        result = {
            "manufacturers": [],
            "products": [],
            "specs": {},
            "technologies": [],
        }

        if not text:
            return result

        # 1. 提取产品型号
        found_products = set()
        for pattern in cls.PRODUCT_PATTERNS:
            for match in pattern.finditer(text):
                found_products.add(match.group(0))
        result["products"] = sorted(found_products)

        # 2. 提取厂商名
        if known_manufacturers:
            text_lower = text.lower()
            result["manufacturers"] = [
                mfr for mfr in known_manufacturers
                if mfr.lower() in text_lower
            ]

        # 3. 提取技术参数
        for spec_name, pattern in cls.SPEC_PATTERNS.items():
            match = pattern.search(text)
            if match:
                if spec_name in ("max_freq_mhz", "flash_kb", "ram_kb"):
                    try:
                        result["specs"][spec_name] = int(match.group(1))
                    except ValueError:
                        result["specs"][spec_name] = match.group(1)
                else:
                    result["specs"][spec_name] = match.group(1)

        # 4. 提取技术关键词（基于 jieba 分词 + 关键词字典）
        tech_keywords = cls._extract_technologies(text)
        result["technologies"] = tech_keywords

        return result

    _TECH_KEYWORD_DICT = {
        "risc-v": "RISC-V",
        "riscv": "RISC-V",
        "freertos": "FreeRTOS",
        "can-fd": "CAN-FD",
        "can fd": "CAN-FD",
        "mqtt": "MQTT",
        "ble": "BLE",
        "bluetooth low energy": "BLE",
        "wifi": "WiFi",
        "zigbee": "Zigbee",
        "thread": "Thread",
        "lora": "LoRa",
        "nb-iot": "NB-IoT",
        "rtos": "RTOS",
        "linux": "嵌入式Linux",
        "aec-q100": "车规级",
        "车规": "车规级",
        "低功耗": "低功耗",
        "低功率": "低功耗",
    }

    @classmethod
    def _extract_technologies(cls, text: str) -> List[str]:
        """从文本中提取技术关键词"""
        text_lower = text.lower()
        found = set()

        # 字典匹配
        for keyword, std_name in cls._TECH_KEYWORD_DICT.items():
            if keyword in text_lower:
                found.add(std_name)

        # jieba 分词辅助识别
        try:
            words = jieba.cut(text)
            for word in words:
                word_lower = word.lower()
                if word_lower in cls._TECH_KEYWORD_DICT:
                    found.add(cls._TECH_KEYWORD_DICT[word_lower])
        except Exception:
            pass

        return sorted(found)
