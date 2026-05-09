"""通知服务 (FE-06)

支持：
- 电子邮件通知（SMTP）
- Webhook 通知（钉钉/飞书/Slack 等）
- 采集失败/连续失败告警
- 日报/周报摘要推送

配置通过环境变量注入，所有通知失败仅记录日志不影响主流程。
"""

import json
import logging
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx

logger = logging.getLogger(__name__)

# 通知配置持久化文件
NOTIFY_CONFIG_FILE = Path(__file__).parent.parent.parent / "config" / "notify_config.json"

DEFAULT_NOTIFY_CONFIG: Dict[str, Any] = {
    "email": {
        "enabled": False,
        "smtp_host": os.getenv("SMTP_HOST", ""),
        "smtp_port": int(os.getenv("SMTP_PORT", "587")),
        "smtp_user": os.getenv("SMTP_USER", ""),
        "smtp_password": os.getenv("SMTP_PASSWORD", ""),
        "from_addr": os.getenv("SMTP_FROM", ""),
        "to_addrs": os.getenv("NOTIFY_EMAIL_TO", ""),
    },
    "webhook": {
        "enabled": False,
        "url": os.getenv("WEBHOOK_URL", ""),
        "secret": os.getenv("WEBHOOK_SECRET", ""),
        "msg_type": "text",  # text / markdown
    },
    "rules": {
        "consecutive_failures": 3,  # 连续失败 N 次后告警
        "daily_summary": True,       # 每日摘要推送
        "weekly_summary": True,      # 每周摘要推送
    },
}


def load_config() -> Dict[str, Any]:
    """加载通知配置（文件优先，否则用默认值）"""
    if NOTIFY_CONFIG_FILE.exists():
        try:
            with open(NOTIFY_CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            # 合并默认值，确保所有字段存在
            merged = DEFAULT_NOTIFY_CONFIG.copy()
            _deep_update(merged, data)
            return merged
        except (json.JSONDecodeError, OSError):
            logger.warning("通知配置文件损坏，使用默认配置")
    return DEFAULT_NOTIFY_CONFIG.copy()


def save_config(config: Dict[str, Any]) -> None:
    """持久化通知配置"""
    NOTIFY_CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(NOTIFY_CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def _deep_update(target: dict, source: dict) -> None:
    """递归合并字典"""
    for key, value in source.items():
        if key in target and isinstance(target[key], dict) and isinstance(value, dict):
            _deep_update(target[key], value)
        else:
            target[key] = value


async def send_email(subject: str, body: str) -> bool:
    """发送邮件通知（异步）"""
    config = load_config()
    email_cfg = config.get("email", {})
    if not email_cfg.get("enabled"):
        return False

    smtp_host = email_cfg.get("smtp_host", "")
    if not smtp_host:
        logger.warning("邮件通知已启用但未配置 SMTP 服务器")
        return False

    try:
        msg = MIMEMultipart()
        msg["From"] = email_cfg["from_addr"]
        msg["To"] = email_cfg["to_addrs"]
        msg["Subject"] = f"[嵌入式厂商平台] {subject}"
        msg.attach(MIMEText(body, "html", "utf-8"))

        # SMTP 是同步操作，用 httpx 线程池无法封装，这里保持同步
        def _send():
            with smtplib.SMTP(smtp_host, email_cfg.get("smtp_port", 587), timeout=10) as server:
                server.starttls()
                server.login(email_cfg["smtp_user"], email_cfg["smtp_password"])
                server.send_message(msg)

        import asyncio
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, _send)
        logger.info(f"邮件已发送: {subject}")
        return True
    except Exception as e:
        logger.error(f"邮件发送失败: {e}")
        return False


async def send_webhook(
    title: str,
    content: str,
    msg_type: str = "text",
) -> bool:
    """发送 Webhook 通知（钉钉/飞书/Slack 等通用接入）"""
    config = load_config()
    webhook_cfg = config.get("webhook", {})
    if not webhook_cfg.get("enabled"):
        return False

    url = webhook_cfg.get("url", "")
    if not url:
        logger.warning("Webhook 已启用但未配置 URL")
        return False

    msg_type = webhook_cfg.get("msg_type", msg_type)

    # 通用 Webhook 格式（兼容钉钉/飞书 Markdown 格式）
    if msg_type == "markdown":
        payload = {
            "msgtype": "markdown",
            "markdown": {
                "title": title,
                "text": content,
            },
        }
    else:
        payload = {
            "msgtype": "text",
            "text": {
                "content": f"{title}\n{content}",
            },
        }

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(url, json=payload)
            if resp.status_code < 400:
                logger.info(f"Webhook 已发送: {title}")
                return True
            else:
                logger.warning(f"Webhook 发送失败: HTTP {resp.status_code} {resp.text[:200]}")
                return False
    except Exception as e:
        logger.error(f"Webhook 请求异常: {e}")
        return False


async def send_alert(title: str, body: str) -> Dict[str, bool]:
    """同时尝试邮件和 Webhook，返回各通道发送结果"""
    results = {"email": False, "webhook": False}
    results["email"] = await send_email(title, body)
    results["webhook"] = await send_webhook(title, body)
    return results
