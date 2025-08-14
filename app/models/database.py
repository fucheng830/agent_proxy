"""
数据库模型定义
"""
from datetime import datetime
from typing import Optional, Dict, Any
import json
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column
from ..core.database import Base


class AgentConfig(Base):
    """Agent配置数据库模型"""
    __tablename__ = "agent_configs"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    agent_id: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    name: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # API配置
    api_key: Mapped[str] = mapped_column(String(500), nullable=False)
    base_url: Mapped[str] = mapped_column(String(500), nullable=False)
    
    # 代理配置
    timeout: Mapped[int] = mapped_column(Integer, default=30)
    max_retries: Mapped[int] = mapped_column(Integer, default=3)
    cache_ttl: Mapped[int] = mapped_column(Integer, default=300)
    
    # 负载均衡配置
    weight: Mapped[int] = mapped_column(Integer, default=1)
    max_connections: Mapped[int] = mapped_column(Integer, default=100)
    
    # 健康检查配置
    health_check_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    health_check_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    health_check_interval: Mapped[int] = mapped_column(Integer, default=30)
    
    # 自定义头部和配置
    custom_headers: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON字符串
    custom_config: Mapped[Optional[str]] = mapped_column(Text, nullable=True)   # JSON字符串
    
    # 状态管理
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_healthy: Mapped[bool] = mapped_column(Boolean, default=True)
    last_health_check: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # 审计字段
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    updated_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    def get_custom_headers(self) -> Dict[str, str]:
        """获取自定义头部"""
        if self.custom_headers:
            try:
                return json.loads(self.custom_headers)
            except json.JSONDecodeError:
                return {}
        return {}
    
    def set_custom_headers(self, headers: Dict[str, str]):
        """设置自定义头部"""
        self.custom_headers = json.dumps(headers) if headers else None
    
    def get_custom_config(self) -> Dict[str, Any]:
        """获取自定义配置"""
        if self.custom_config:
            try:
                return json.loads(self.custom_config)
            except json.JSONDecodeError:
                return {}
        return {}
    
    def set_custom_config(self, config: Dict[str, Any]):
        """设置自定义配置"""
        self.custom_config = json.dumps(config) if config else None
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "id": self.id,
            "agent_id": self.agent_id,
            "name": self.name,
            "description": self.description,
            "api_key": self.api_key,
            "base_url": self.base_url,
            "timeout": self.timeout,
            "max_retries": self.max_retries,
            "cache_ttl": self.cache_ttl,
            "weight": self.weight,
            "max_connections": self.max_connections,
            "health_check_enabled": self.health_check_enabled,
            "health_check_url": self.health_check_url,
            "health_check_interval": self.health_check_interval,
            "custom_headers": self.get_custom_headers(),
            "custom_config": self.get_custom_config(),
            "is_active": self.is_active,
            "is_healthy": self.is_healthy,
            "last_health_check": self.last_health_check.isoformat() if self.last_health_check else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "created_by": self.created_by,
            "updated_by": self.updated_by,
        }


class ProxyLog(Base):
    """代理请求日志数据库模型"""
    __tablename__ = "proxy_logs"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    agent_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    
    # 请求信息
    request_method: Mapped[str] = mapped_column(String(10), nullable=False)
    request_path: Mapped[str] = mapped_column(String(1000), nullable=False)
    request_headers: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON
    request_body_size: Mapped[int] = mapped_column(Integer, default=0)
    
    # 响应信息
    response_status: Mapped[int] = mapped_column(Integer, nullable=False)
    response_headers: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON
    response_body_size: Mapped[int] = mapped_column(Integer, default=0)
    
    # 性能指标
    duration_ms: Mapped[float] = mapped_column(Integer, nullable=False)  # 毫秒
    target_url: Mapped[str] = mapped_column(String(1000), nullable=False)
    
    # 错误信息
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    
    # 时间戳
    timestamp: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), index=True)
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "id": self.id,
            "agent_id": self.agent_id,
            "request_method": self.request_method,
            "request_path": self.request_path,
            "request_headers": json.loads(self.request_headers) if self.request_headers else None,
            "request_body_size": self.request_body_size,
            "response_status": self.response_status,
            "response_headers": json.loads(self.response_headers) if self.response_headers else None,
            "response_body_size": self.response_body_size,
            "duration_ms": self.duration_ms,
            "target_url": self.target_url,
            "error_message": self.error_message,
            "retry_count": self.retry_count,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }
