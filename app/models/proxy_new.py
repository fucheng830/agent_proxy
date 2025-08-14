"""
代理服务数据模型
"""
from typing import Dict, List, Optional, Any
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from pydantic import BaseModel, Field, HttpUrl


class LoadBalanceStrategy(str, Enum):
    """负载均衡策略"""
    ROUND_ROBIN = "round_robin"
    WEIGHTED_ROUND_ROBIN = "weighted_round_robin"
    LEAST_CONNECTIONS = "least_connections"
    RANDOM = "random"


class ProxyMethod(str, Enum):
    """HTTP方法"""
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
    PATCH = "PATCH"
    HEAD = "HEAD"
    OPTIONS = "OPTIONS"


class TargetStatus(str, Enum):
    """目标服务器状态"""
    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


# 响应和错误模型
class ProxyResponse(BaseModel):
    """代理响应模型"""
    status_code: int
    headers: Dict[str, str]
    content: bytes
    from_cache: bool = False
    
    class Config:
        arbitrary_types_allowed = True


class ProxyError(Exception):
    """代理错误类"""
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


# 数据库相关的Pydantic模型
class ProxyConfigBase(BaseModel):
    """代理配置基础模型"""
    agent_id: str = Field(..., description="Agent唯一标识符")
    name: Optional[str] = Field(None, description="配置名称")
    description: Optional[str] = Field(None, description="配置描述")
    api_key: str = Field(..., description="API密钥")
    base_url: HttpUrl = Field(..., description="目标服务器基础URL")
    
    # 代理配置
    timeout: int = Field(default=30, ge=1, le=300, description="超时时间(秒)")
    max_retries: int = Field(default=3, ge=0, le=10, description="最大重试次数")
    cache_ttl: int = Field(default=300, ge=0, description="缓存TTL(秒)")
    
    # 负载均衡配置
    weight: int = Field(default=1, ge=1, le=100, description="权重")
    max_connections: int = Field(default=100, ge=1, description="最大连接数")
    
    # 健康检查配置
    health_check_enabled: bool = Field(default=True, description="启用健康检查")
    health_check_url: Optional[HttpUrl] = Field(None, description="健康检查URL")
    health_check_interval: int = Field(default=30, ge=10, description="健康检查间隔(秒)")
    
    # 自定义配置
    custom_headers: Optional[Dict[str, str]] = Field(None, description="自定义请求头")
    custom_config: Optional[Dict[str, Any]] = Field(None, description="自定义配置")
    
    # 状态
    is_active: bool = Field(default=True, description="是否激活")


class ProxyConfigCreate(ProxyConfigBase):
    """创建代理配置的请求模型"""
    pass


class ProxyConfigUpdate(BaseModel):
    """更新代理配置的请求模型"""
    name: Optional[str] = Field(None, description="配置名称")
    description: Optional[str] = Field(None, description="配置描述")
    api_key: Optional[str] = Field(None, description="API密钥")
    base_url: Optional[HttpUrl] = Field(None, description="目标服务器基础URL")
    
    # 代理配置
    timeout: Optional[int] = Field(None, ge=1, le=300, description="超时时间(秒)")
    max_retries: Optional[int] = Field(None, ge=0, le=10, description="最大重试次数")
    cache_ttl: Optional[int] = Field(None, ge=0, description="缓存TTL(秒)")
    
    # 负载均衡配置
    weight: Optional[int] = Field(None, ge=1, le=100, description="权重")
    max_connections: Optional[int] = Field(None, ge=1, description="最大连接数")
    
    # 健康检查配置
    health_check_enabled: Optional[bool] = Field(None, description="启用健康检查")
    health_check_url: Optional[HttpUrl] = Field(None, description="健康检查URL")
    health_check_interval: Optional[int] = Field(None, ge=10, description="健康检查间隔(秒)")
    
    # 自定义配置
    custom_headers: Optional[Dict[str, str]] = Field(None, description="自定义请求头")
    custom_config: Optional[Dict[str, Any]] = Field(None, description="自定义配置")
    
    # 状态
    is_active: Optional[bool] = Field(None, description="是否激活")


class ProxyConfigResponse(ProxyConfigBase):
    """代理配置响应模型"""
    id: int = Field(..., description="配置ID")
    is_healthy: bool = Field(..., description="是否健康")
    last_health_check: Optional[datetime] = Field(None, description="最后健康检查时间")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")
    created_by: Optional[str] = Field(None, description="创建者")
    updated_by: Optional[str] = Field(None, description="更新者")
    
    class Config:
        from_attributes = True


# 保留原有的模型以兼容现有代码
class ProxyTargetCreate(BaseModel):
    """创建代理目标的请求模型"""
    url: HttpUrl = Field(..., description="目标服务器URL")
    weight: int = Field(default=1, ge=1, le=100, description="权重")
    max_connections: int = Field(default=100, ge=1, description="最大连接数")
    health_check_url: Optional[HttpUrl] = Field(None, description="健康检查URL")


class ProxyTargetResponse(BaseModel):
    """代理目标的响应模型"""
    url: str
    weight: int
    max_connections: int
    health_check_url: Optional[str]
    status: TargetStatus
    active_connections: int
    total_requests: int
    failed_requests: int
    last_health_check: Optional[datetime]


# 通用代理配置模型（兼容原有系统）
class LegacyProxyConfigCreate(BaseModel):
    """创建代理配置的请求模型（原有系统兼容）"""
    name: str = Field(..., min_length=1, max_length=100, description="配置名称")
    targets: List[ProxyTargetCreate] = Field(..., min_items=1, description="目标服务器列表")
    load_balance_strategy: LoadBalanceStrategy = Field(default=LoadBalanceStrategy.ROUND_ROBIN, description="负载均衡策略")
    enable_caching: bool = Field(default=False, description="启用缓存")
    cache_ttl: int = Field(default=300, ge=0, description="缓存TTL(秒)，0表示禁用缓存")
    health_check_interval: int = Field(default=30, ge=5, description="健康检查间隔(秒)")
    max_retries: int = Field(default=3, ge=0, le=10, description="最大重试次数")
    timeout: int = Field(default=30, ge=1, le=300, description="超时时间(秒)")
    
    # Agent配置字段
    api_key: Optional[str] = Field(None, description="API认证密钥")
    headers: Optional[Dict[str, str]] = Field(None, description="自定义请求头")


class LegacyProxyConfigResponse(BaseModel):
    """代理配置的响应模型（原有系统兼容）"""
    name: str
    targets: List[ProxyTargetResponse]
    load_balance_strategy: LoadBalanceStrategy
    enable_caching: bool
    cache_ttl: int
    health_check_interval: int
    max_retries: int
    timeout: int
    created_at: datetime
    updated_at: Optional[datetime]


# 数据类模型
@dataclass
class ProxyTarget:
    """代理目标服务器数据类"""
    url: str
    weight: int = 1
    max_connections: int = 100
    health_check_url: Optional[str] = None
    status: TargetStatus = TargetStatus.UNKNOWN
    active_connections: int = 0
    total_requests: int = 0
    failed_requests: int = 0
    last_health_check: Optional[datetime] = None


@dataclass  
class ProxyConfig:
    """代理配置数据类"""
    name: str
    targets: List[ProxyTarget] = field(default_factory=list)
    load_balance_strategy: LoadBalanceStrategy = LoadBalanceStrategy.ROUND_ROBIN
    enable_caching: bool = False
    cache_ttl: int = 300
    health_check_interval: int = 30
    max_retries: int = 3
    timeout: int = 30
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    
    # 统计信息
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    cached_requests: int = 0
    
    # Agent配置字段
    api_key: Optional[str] = None
    headers: Optional[Dict[str, str]] = None


@dataclass
class ProxyRequest:
    """代理请求数据类"""
    method: ProxyMethod
    path: str
    headers: Dict[str, str] = field(default_factory=dict)
    params: Dict[str, Any] = field(default_factory=dict)
    body: Optional[bytes] = None


# 统计和监控模型
class ProxyStatsResponse(BaseModel):
    """代理统计响应模型"""
    config_name: str
    total_requests: int
    successful_requests: int
    failed_requests: int
    cached_requests: int
    cache_hit_rate: float
    average_response_time: float
    targets_status: List[Dict[str, Any]]
