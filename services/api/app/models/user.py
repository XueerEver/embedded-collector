"""用户数据模型 — P1 简易版：仅 admin 单用户"""

from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class User(BaseModel):
    """平台用户"""

    __tablename__ = "users"

    username: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False, comment="用户名"
    )
    email: Mapped[Optional[str]] = mapped_column(
        String(255), unique=True, comment="邮箱"
    )
    password_hash: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="bcrypt 密码哈希"
    )
    role: Mapped[str] = mapped_column(
        String(50),
        default="admin",
        comment="超级管理员/内容管理员/认证工程师/普通用户/只读访客",
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, comment="账号启用状态"
    )
    avatar_url: Mapped[Optional[str]] = mapped_column(Text, comment="头像 URL")
    profile: Mapped[dict] = mapped_column(
        JSONB,
        default=dict,
        comment="{interested_tags, interested_manufacturers, want_to_learn, learning_log}",
    )
    api_quota_daily: Mapped[int] = mapped_column(
        Integer, default=10000, comment="每日 API 调用配额"
    )
    last_login_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), comment="最后登录时间"
    )

    def __repr__(self) -> str:
        return f"<User {self.username} [{self.role}]>"
