"""种子数据脚本 — 预置 10 家主流嵌入式厂商和常见技术标签"""

import asyncio
import os
import sys

# 将项目根目录（/app）加入路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import async_session_factory
from app.core.security import hash_password
from app.models.manufacturer import Manufacturer
from app.models.tag import Tag
from app.models.collection_task import CollectionTask
from app.models.user import User

# 预置采集任务
SEED_TASKS = [
    {
        "name": "ST 官网新闻采集",
        "spider_name": "st",
        "cron_expression": "0 3 * * *",
        "group_name": "MCU厂商",
        "is_enabled": True,
    },
    {
        "name": "Espressif 乐鑫新闻采集",
        "spider_name": "espressif",
        "cron_expression": "0 */6 * * *",
        "group_name": "模组厂商",
        "is_enabled": True,
    },
]

# 预置厂商数据
SEED_MANUFACTURERS = [
    {
        "name": "意法半导体",
        "name_en": "STMicroelectronics",
        "short_name": "ST",
        "country": "瑞士/法国",
        "website": "https://www.st.com",
        "stock_code": "STM",
        "founded_year": 1987,
        "category": "MCU厂商",
        "description": "全球领先的半导体供应商，STM32 系列 MCU 在嵌入式领域占据主导地位。",
        "tags": ["MCU", "MPU", "传感器", "功率器件", "车规级"],
    },
    {
        "name": "德州仪器",
        "name_en": "Texas Instruments",
        "short_name": "TI",
        "country": "美国",
        "website": "https://www.ti.com",
        "stock_code": "TXN",
        "founded_year": 1930,
        "category": "MCU厂商",
        "description": "模拟与嵌入式处理芯片巨头，MSP430/C2000/CC 系列广泛使用。",
        "tags": ["MCU", "模拟芯片", "电源管理", "无线连接"],
    },
    {
        "name": "恩智浦半导体",
        "name_en": "NXP Semiconductors",
        "short_name": "NXP",
        "country": "荷兰",
        "website": "https://www.nxp.com",
        "stock_code": "NXPI",
        "founded_year": 2006,
        "category": "MCU厂商",
        "description": "前身为飞利浦半导体，i.MX 和 LPC 系列在汽车与工业领域广泛应用。",
        "tags": ["MCU", "MPU", "车规级", "NFC", "安全芯片"],
    },
    {
        "name": "瑞萨电子",
        "name_en": "Renesas Electronics",
        "short_name": "Renesas",
        "country": "日本",
        "website": "https://www.renesas.com",
        "stock_code": "6723.T",
        "founded_year": 2010,
        "category": "MCU厂商",
        "description": "由日立、三菱、NEC 半导体部门合并而成，RA/RX/RL78 系列覆盖全场景。",
        "tags": ["MCU", "MPU", "车规级", "工业级", "低功耗"],
    },
    {
        "name": "微芯科技",
        "name_en": "Microchip Technology",
        "short_name": "Microchip",
        "country": "美国",
        "website": "https://www.microchip.com",
        "stock_code": "MCHP",
        "founded_year": 1989,
        "category": "MCU厂商",
        "description": "PIC 和 AVR 系列 MCU 的创造者，通过收购 Atmel 进一步壮大。",
        "tags": ["MCU", "FPGA", "模拟芯片", "存储器"],
    },
    {
        "name": "英飞凌科技",
        "name_en": "Infineon Technologies",
        "short_name": "Infineon",
        "country": "德国",
        "website": "https://www.infineon.com",
        "stock_code": "IFX.DE",
        "founded_year": 1999,
        "category": "MCU厂商",
        "description": "汽车电子与功率半导体领导者，XMC/PSoC 系列 MCU 在工业中表现突出。",
        "tags": ["MCU", "功率器件", "车规级", "安全芯片", "传感器"],
    },
    {
        "name": "芯原微电子",
        "name_en": "Espressif Systems",
        "short_name": "Espressif",
        "country": "中国",
        "website": "https://www.espressif.com",
        "stock_code": "688018.SH",
        "founded_year": 2008,
        "category": "模组厂商",
        "description": "乐鑫科技，ESP32/ESP8266 Wi-Fi+BT SoC 在 IoT 领域极具影响力。",
        "tags": ["WiFi", "蓝牙", "IoT", "RISC-V", "SoC"],
    },
    {
        "name": "Nordic Semiconductor",
        "name_en": "Nordic Semiconductor",
        "short_name": "Nordic",
        "country": "挪威",
        "website": "https://www.nordicsemi.com",
        "stock_code": "NOD.OL",
        "founded_year": 1983,
        "category": "模组厂商",
        "description": "蓝牙低功耗 (BLE) 芯片领导者，nRF52/nRF53 系列在可穿戴设备中广泛使用。",
        "tags": ["蓝牙", "BLE", "IoT", "Thread", "Zigbee"],
    },
    {
        "name": "赛灵思（AMD）",
        "name_en": "Xilinx (AMD)",
        "short_name": "Xilinx",
        "country": "美国",
        "website": "https://www.xilinx.com",
        "stock_code": "AMD",
        "founded_year": 1984,
        "category": "MCU厂商",
        "description": "FPGA 发明者，现为 AMD 子公司。Zynq 系列 SoC+FPGA 在嵌入式视觉与加速中广泛使用。",
        "tags": ["FPGA", "SoC", "AI加速", "嵌入式视觉"],
    },
    {
        "name": "芯科科技",
        "name_en": "Silicon Labs",
        "short_name": "SiliconLabs",
        "country": "美国",
        "website": "https://www.silabs.com",
        "stock_code": "SLAB",
        "founded_year": 1996,
        "category": "模组厂商",
        "description": "专注 IoT 无线连接，EFM32/EFR32 系列 MCU 在 Zigbee/Thread/BLE 领域领先。",
        "tags": ["IoT", "Zigbee", "Thread", "BLE", "MCU"],
    },
]

# 预置技术标签
SEED_TAGS = [
    # 技术标签
    ("MCU", "tech", "微控制器", "#1E90FF"),
    ("MPU", "tech", "微处理器", "#4B0082"),
    ("SoC", "tech", "片上系统", "#8B0000"),
    ("FPGA", "tech", "现场可编程门阵列", "#2E8B57"),
    ("RISC-V", "tech", "开源指令集架构", "#FF6347"),
    ("Cortex-M", "tech", "ARM Cortex-M 系列内核", "#4682B4"),
    ("Cortex-A", "tech", "ARM Cortex-A 系列内核", "#6A5ACD"),
    ("RTOS", "tech", "实时操作系统", "#20B2AA"),
    ("FreeRTOS", "tech", "开源实时操作系统", "#3CB371"),
    ("IoT", "tech", "物联网相关技术", "#00CED1"),
    ("WiFi", "tech", "Wi-Fi 无线连接", "#1E90FF"),
    ("BLE", "tech", "蓝牙低功耗", "#6495ED"),
    ("Zigbee", "tech", "Zigbee 无线协议", "#7B68EE"),
    ("MQTT", "tech", "消息队列遥测传输协议", "#8A2BE2"),
    ("CAN-FD", "tech", "CAN-FD 总线协议", "#A52A2A"),
    ("LINUX", "tech", "嵌入式 Linux", "#FFA500"),
    ("车规级", "tech", "通过 AEC-Q100 认证", "#FF4500"),
    ("工业级", "tech", "-40°C~85°C 温宽", "#708090"),
    ("低功耗", "tech", "超低功耗设计", "#228B22"),
    ("安全芯片", "tech", "硬件安全模块", "#B22222"),
    ("AI加速", "tech", "AI/ML 硬件加速", "#9932CC"),
    ("传感器", "tech", "MEMS/环境传感器", "#556B2F"),
    # 商业标签
    ("融资", "business", "厂商融资动态", "#FFD700"),
    ("新品发布", "business", "新产品/新系列发布", "#32CD32"),
    ("停产通知", "business", "EOL/停产公告", "#FF0000"),
    ("高管变动", "business", "管理层人事变动", "#DDA0DD"),
    ("展会活动", "business", "行业展会/研讨会", "#FF69B4"),
    ("收购", "business", "并购/收购动态", "#DC143C"),
]


async def seed_tags(session: AsyncSession):
    """插入预置标签（幂等）"""
    for name, category, desc, color in SEED_TAGS:
        result = await session.execute(select(Tag).where(Tag.name == name))
        if result.scalar_one_or_none() is None:
            session.add(Tag(name=name, category=category, description=desc, color=color))
    print(f"  ✓ 标签数据已处理: {len(SEED_TAGS)} 条")


async def seed_manufacturers(session: AsyncSession):
    """插入预置厂商（幂等）"""
    for mfr_data in SEED_MANUFACTURERS:
        result = await session.execute(
            select(Manufacturer).where(Manufacturer.short_name == mfr_data["short_name"])
        )
        if result.scalar_one_or_none() is None:
            session.add(Manufacturer(**mfr_data))
    print(f"  ✓ 厂商数据已处理: {len(SEED_MANUFACTURERS)} 条")


async def seed_admin_user(session: AsyncSession):
    """确保管理员账号存在"""
    result = await session.execute(
        select(User).where(User.username == settings.ADMIN_USERNAME)
    )
    admin = result.scalar_one_or_none()
    if admin is None:
        admin = User(
            username=settings.ADMIN_USERNAME,
            email="admin@embedded-collector.local",
            password_hash=hash_password(settings.ADMIN_PASSWORD),
            role="admin",
        )
        session.add(admin)
        print(f"  ✓ 管理员账号已创建: {settings.ADMIN_USERNAME}")
    else:
        print(f"  ✓ 管理员账号已存在: {settings.ADMIN_USERNAME}")


async def seed_collection_tasks(session: AsyncSession):
    """插入预置采集任务（幂等）"""
    for task_data in SEED_TASKS:
        result = await session.execute(
            select(CollectionTask).where(CollectionTask.spider_name == task_data["spider_name"])
        )
        if result.scalar_one_or_none() is None:
            session.add(CollectionTask(**task_data))
    print(f"  ✓ 采集任务已处理: {len(SEED_TASKS)} 条")


async def main():
    """执行种子数据填充"""
    print("=" * 50)
    print("  嵌入式厂商信息采集与分析平台 — 种子数据填充")
    print("=" * 50)

    async with async_session_factory() as session:
        await seed_admin_user(session)
        await seed_tags(session)
        await seed_manufacturers(session)
        await seed_collection_tasks(session)
        await session.commit()

    print("=" * 50)
    print("  种子数据填充完成！")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
