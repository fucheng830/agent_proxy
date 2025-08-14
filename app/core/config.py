"""
应用配置管理
"""
import os
from typing import List, Optional, Dict
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置"""
    
    # 应用基本信息
    APP_NAME: str = Field(default="Universal Proxy", description="应用名称")
    APP_VERSION: str = Field(default="1.0.0", description="应用版本")
    DEBUG: bool = Field(default=True, description="调试模式")
    
    # 服务配置
    HOST: str = Field(default="0.0.0.0", description="服务监听地址")
    PORT: int = Field(default=8000, description="服务端口")
    
    # 数据库配置
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://postgres:password@localhost:5432/hr_recruitment",
        description="PostgreSQL数据库连接URL"
    )
    
    # PostgreSQL详细配置
    POSTGRES_SERVER: str = Field(default="localhost", description="PostgreSQL服务器地址")
    POSTGRES_USER: str = Field(default="postgres", description="PostgreSQL用户名")
    POSTGRES_PASSWORD: str = Field(default="password", description="PostgreSQL密码")
    POSTGRES_DB: str = Field(default="hr_recruitment", description="PostgreSQL数据库名")
    POSTGRES_PORT: int = Field(default=5432, description="PostgreSQL端口")
    
    # Redis配置
    REDIS_URL: str = Field(default="redis://localhost:6379/0", description="Redis连接URL")
    
    # 日志配置
    LOG_LEVEL: str = Field(default="INFO", description="日志级别")
    LOG_FILE: str = Field(default="logs/proxy.log", description="日志文件路径")
    
    # 代理配置
    DEFAULT_TIMEOUT: int = Field(default=30, description="默认超时时间(秒)")
    DEFAULT_MAX_RETRIES: int = Field(default=3, description="默认最大重试次数")
    DEFAULT_CACHE_TTL: int = Field(default=300, description="默认缓存TTL(秒)")
    DEFAULT_HEALTH_CHECK_INTERVAL: int = Field(default=30, description="默认健康检查间隔(秒)")
    
    # 兼容性字段（从.env文件读取）
    MAX_RETRIES: Optional[int] = Field(default=None, description="最大重试次数（兼容性）")
    CACHE_TTL: Optional[int] = Field(default=None, description="缓存TTL（兼容性）")
    
    # 缓存配置
    CACHE_SIZE: int = Field(default=1000, description="缓存大小限制")
    CACHE_CLEANUP_INTERVAL: int = Field(default=60, description="缓存清理间隔(秒)")
    
    # 连接池配置
    MAX_CONNECTIONS: int = Field(default=100, description="最大连接数")
    MAX_CONNECTIONS_PER_HOST: int = Field(default=30, description="每个主机最大连接数")
    CONNECTION_TIMEOUT: int = Field(default=10, description="连接超时时间(秒)")
    
    # 监控配置
    ENABLE_METRICS: bool = Field(default=True, description="启用指标收集")
    METRICS_PATH: str = Field(default="/metrics", description="指标路径")
    
    # 安全配置
    ALLOWED_ORIGINS: List[str] = Field(default=["*"], description="允许的跨域来源")
    MAX_REQUEST_SIZE: int = Field(default=10 * 1024 * 1024, description="最大请求大小(字节)")
    
    # Agent配置 - 支持预定义的agent配置（将迁移到数据库）
    LEGACY_AGENT_CONFIGS: Dict[str, Dict[str, str]] = Field(
        default={
            "64d891a9-342f-40eb-8bc2-8ec29d71f84d": {  # 修正的agent_id
                "api_key": "app-vuDt4VAYhWKYuyZ9y1tpXqzi",  # 修正的api_key
                "base_url": "http://82.156.12.112:6317/"
            }
        },
        description="预定义的Agent配置（将迁移到数据库）"
    )
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# 全局配置实例
settings = Settings()
