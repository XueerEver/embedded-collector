"""实体消歧模块 — 简称→正式名映射表，上下文判别的实体识别 (DP-02)"""

from typing import Dict, List, Optional


class EntityResolver:
    """实体识别与消歧

    功能：
    1. 将简称/俗称映射到标准实体名
    2. 根据上下文判别技术术语的语义（如 "嵌入式Linux" vs "Linux服务器"）
    3. 将文本中提及的实体链接到数据库中的 UUID
    """

    # 厂商简称 → 标准名映射
    MANUFACTURER_ALIAS: Dict[str, str] = {
        "st": "意法半导体",
        "stm": "意法半导体",
        "stmicro": "意法半导体",
        "stmicroelectronics": "意法半导体",
        "ti": "德州仪器",
        "texas instruments": "德州仪器",
        "nxp": "恩智浦半导体",
        "freescale": "恩智浦半导体",
        "nxp semiconductors": "恩智浦半导体",
        "renesas": "瑞萨电子",
        "microchip": "微芯科技",
        "atmel": "微芯科技",
        "infineon": "英飞凌科技",
        "espressif": "乐鑫科技",
        "espressif systems": "乐鑫科技",
        "nordic": "Nordic Semiconductor",
        "nordic semiconductor": "Nordic Semiconductor",
        "silicon labs": "芯科科技",
        "silabs": "芯科科技",
        "xilinx": "赛灵思",
        "amd": "赛灵思",
    }

    # 技术术语消歧规则
    TECH_DISAMBIGUATION: Dict[str, List[str]] = {
        # "关键词": ["嵌入式上下文必须有的词", "排除上下文关键词"]
        "linux": {
            "embedded_context": ["embedded", "yocto", "buildroot", "busybox", "u-boot", "kernel module",
                                 "device tree", "arm", "cortex", "交叉编译", "嵌入式", "raspberry",
                                 "beaglebone", "imx", "stm32mp"],
            "server_context": ["server", "ubuntu", "centos", "debian", "apache", "nginx", "docker",
                               "kubernetes", "cloud", "数据中心"],
        },
        "python": {
            "embedded_context": ["micropython", "circuitpython", "mcu", "raspberry pi pico", "esp32"],
            "ml_context": ["numpy", "pandas", "tensorflow", "pytorch", "机器学习"],
        },
    }

    @classmethod
    def resolve_manufacturers(cls, text: str) -> List[str]:
        """从文本中识别并消歧厂商名

        Returns:
            标准化的厂商中文名列表
        """
        text_lower = text.lower()
        found = set()

        for alias, standard_name in cls.MANUFACTURER_ALIAS.items():
            if alias in text_lower:
                found.add(standard_name)

        return sorted(found)

    @classmethod
    def resolve_context(cls, text: str, term: str) -> str:
        """根据上下文判断技术术语的具体语义

        Args:
            text: 完整文本
            term: 需要消歧的术语（如 "linux"）

        Returns:
            上下文标签，如 "embedded", "server", "general"
        """
        if term not in cls.TECH_DISAMBIGUATION:
            return "general"

        text_lower = text.lower()
        rules = cls.TECH_DISAMBIGUATION[term]

        # 检查嵌入式上下文
        for keyword in rules.get("embedded_context", []):
            if keyword.lower() in text_lower:
                return "embedded"

        # 检查排斥上下文
        for keyword in rules.get("server_context", rules.get("ml_context", [])):
            if keyword.lower() in text_lower:
                return "server" if "server_context" in rules else "ml"

        return "general"

    @classmethod
    def resolve_entities(cls, text: str) -> Dict:
        """全局实体识别

        Returns:
            {
                "manufacturers": ["意法半导体", ...],
                "products": [],
                "technologies": []
            }
        """
        return {
            "manufacturers": cls.resolve_manufacturers(text),
            "products": [],
            "technologies": [],
        }
