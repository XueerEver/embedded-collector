"""应用配置管理 — 从环境变量读取所有配置项

支持两种配置方式：
1. 直接设置完整 URL（DATABASE_URL / REDIS_URL）—— 优先使用
2. 分别设置主机/端口/用户名等组件 —— 程序自动拼接
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用全局配置"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- 应用 ---
    APP_NAME: str = "嵌入式厂商信息采集与分析平台"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # --- 数据库（可选直接 URL 或组件拼接） ---
    DATABASE_URL: str = ""
    DATABASE_URL_SYNC: str = ""

    POSTGRES_USER: str = "ec_admin"
    POSTGRES_PASSWORD: str = "ec_pass_2024"
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "embedded_collector"

    @property
    def async_database_url(self) -> str:
        """构建异步数据库连接 URL（优先使用直接配置）"""
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @property
    def sync_database_url(self) -> str:
        """构建同步数据库连接 URL（优先使用直接配置）"""
        if self.DATABASE_URL_SYNC:
            return self.DATABASE_URL_SYNC
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # --- Neo4j ---
    NEO4J_URI: str = "bolt://neo4j:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "ec_neo4j_2024"

    # --- Redis ---
    REDIS_URL: str = ""
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0

    @property
    def redis_url(self) -> str:
        """构建 Redis 连接 URL（优先使用直接配置）"""
        return self.REDIS_URL or f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    # --- Elasticsearch ---
    ELASTICSEARCH_URL: str = "http://elasticsearch:9200"

    @property
    def es_host(self) -> str:
        """获取 ES 连接地址"""
        return self.ELASTICSEARCH_URL

    # --- MinIO ---
    MINIO_ENDPOINT: str = "minio:9000"
    MINIO_USER: str = "ec_minio_admin"
    MINIO_PASSWORD: str = "ec_minio_2024"
    MINIO_SECURE: bool = False

    @property
    def minio_endpoint(self) -> str:
        """获取 MinIO 连接端点"""
        return self.MINIO_ENDPOINT

    # --- JWT ---
    JWT_SECRET: str = "change-this-to-a-random-secret-string"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # --- 管理员 ---
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "change-this-password"

    # --- LLM ---
    LLM_PROVIDER: str = "deepseek"
    LLM_API_BASE: str = "https://api.deepseek.com"
    LLM_API_KEY: str = ""
    LLM_MODEL: str = "deepseek-chat"


settings = Settings()
