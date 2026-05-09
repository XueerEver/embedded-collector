"""采集服务 — ORM 模型引用（确保表结构在引擎上下文中注册）"""

import sys
import os

# 确保 API 服务的模型可导入（通过 volume 挂载到 /api_app）
sys.path.insert(0, "/api_app")

# 导入 API 服务的 ORM 模型基类，确保表映射可用
from app.core.database import Base  # noqa: F401,E402
from app.models.article import Article  # noqa: F401,E402
from app.models.manufacturer import Manufacturer  # noqa: F401,E402
from app.models.product import Product  # noqa: F401,E402
