"""
Agent代理服务 - 基于PostgreSQL的代理配置管理
"""
import asyncio
import json
import time
from typing import Dict, List, Optional, Any, Tuple
from urllib.parse import urljoin, urlparse
import aiohttp
from aiohttp import ClientTimeout, ClientSession, ClientResponse
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import logging

from ..core.config import settings
from ..models.proxy import ProxyResponse, ProxyError
from ..core.database import get_db
from ..services.agent_repository import AgentConfigRepository, ProxyLogRepository
from ..models.database import AgentConfig

logger = logging.getLogger(__name__)


@dataclass
class AgentProxyService:
    """Agent代理服务 - 基于数据库的配置管理"""
    
    # 连接会话管理
    _session: Optional[ClientSession] = field(default=None, init=False)
    _agent_configs_cache: Dict[str, AgentConfig] = field(default_factory=dict, init=False)
    _cache_expiry: Dict[str, datetime] = field(default_factory=dict, init=False)
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        await self.start()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器退出"""
        await self.close()
    
    async def start(self):
        """启动代理服务"""
        if not self._session:
            timeout = ClientTimeout(
                total=settings.DEFAULT_TIMEOUT,
                connect=settings.CONNECTION_TIMEOUT
            )
            
            connector = aiohttp.TCPConnector(
                limit=settings.MAX_CONNECTIONS,
                limit_per_host=settings.MAX_CONNECTIONS_PER_HOST,
                ttl_dns_cache=300,
                use_dns_cache=True,
                enable_cleanup_closed=True
            )
            
            self._session = ClientSession(
                timeout=timeout,
                connector=connector,
                headers={"User-Agent": "Universal-Proxy/1.0"}
            )
        
        logger.info("Agent代理服务已启动")
    
    async def close(self):
        """关闭代理服务"""
        if self._session:
            await self._session.close()
            self._session = None
        logger.info("Agent代理服务已关闭")
    
    async def get_agent_config(self, agent_id: str) -> Optional[AgentConfig]:
        """获取Agent配置（带缓存）"""
        # 检查缓存
        if agent_id in self._agent_configs_cache:
            expiry = self._cache_expiry.get(agent_id, datetime.min)
            if datetime.utcnow() < expiry:
                return self._agent_configs_cache[agent_id]
        
        # 从数据库获取
        async for db in get_db():
            repo = AgentConfigRepository(db)
            config = await repo.get_by_agent_id(agent_id)
            
            if config and config.is_active:
                # 更新缓存
                self._agent_configs_cache[agent_id] = config
                self._cache_expiry[agent_id] = datetime.utcnow() + timedelta(seconds=config.cache_ttl)
                return config
            break
        
        return None
    
    def _clean_headers(self, headers: Dict[str, str]) -> Dict[str, str]:
        """清理请求头，移除可能冲突的头部"""
        headers_to_remove = {
            "host", "content-length", "transfer-encoding", 
            "content-encoding", "connection", "keep-alive",
            "proxy-connection", "upgrade", "te"
        }
        
        cleaned_headers = {}
        for key, value in headers.items():
            if key.lower() not in headers_to_remove:
                cleaned_headers[key] = value
        
        return cleaned_headers
    
    async def forward_agent_request(
        self,
        agent_id: str,
        method: str,
        path: str,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, Any]] = None,
        body: Optional[bytes] = None
    ) -> ProxyResponse:
        """转发Agent API请求"""
        start_time = time.time()
        
        # 获取Agent配置
        config = await self.get_agent_config(agent_id)
        if not config:
            logger.warning(f"Agent配置未找到: {agent_id}")
            return ProxyResponse(
                status_code=404,
                headers={},
                content=json.dumps({"error": f"Agent {agent_id} not found"}).encode(),
                from_cache=False
            )
        
        # 准备请求头
        request_headers = self._clean_headers(headers or {})
        
        # 添加认证头
        if config.api_key:
            request_headers["Authorization"] = f"Bearer {config.api_key}"
        
        # 合并自定义头部
        custom_headers = config.get_custom_headers()
        request_headers.update(custom_headers)
        
        # 构建目标URL
        target_url = urljoin(config.base_url.rstrip('/') + '/', path.lstrip('/'))
        
        # 执行请求
        try:
            timeout = ClientTimeout(total=config.timeout)
            
            async with self._session.request(
                method=method,
                url=target_url,
                headers=request_headers,
                params=params,
                data=body,
                timeout=timeout,
                allow_redirects=False
            ) as response:
                
                # 读取响应内容
                content = await response.read()
                
                # 清理响应头
                response_headers = self._clean_headers(dict(response.headers))
                
                # 计算请求时长
                duration_ms = (time.time() - start_time) * 1000
                
                # 记录访问日志
                await self._log_request(
                    agent_id=agent_id,
                    request_method=method,
                    request_path=path,
                    response_status=response.status,
                    duration_ms=duration_ms,
                    target_url=target_url,
                    request_headers=headers,
                    response_headers=dict(response.headers),
                    request_body_size=len(body) if body else 0,
                    response_body_size=len(content)
                )
                
                logger.info(
                    f"Agent请求转发成功: {agent_id} {method} {path} -> "
                    f"{response.status} ({duration_ms:.2f}ms)"
                )
                
                return ProxyResponse(
                    status_code=response.status,
                    headers=response_headers,
                    content=content,
                    from_cache=False
                )
                
        except asyncio.TimeoutError:
            duration_ms = (time.time() - start_time) * 1000
            error_msg = f"Request timeout after {config.timeout}s"
            
            await self._log_request(
                agent_id=agent_id,
                request_method=method,
                request_path=path,
                response_status=504,
                duration_ms=duration_ms,
                target_url=target_url,
                error_message=error_msg
            )
            
            logger.error(f"Agent请求超时: {agent_id} {method} {path} ({duration_ms:.2f}ms)")
            
            return ProxyResponse(
                status_code=504,
                headers={"Content-Type": "application/json"},
                content=json.dumps({"error": error_msg}).encode(),
                from_cache=False
            )
            
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            error_msg = f"Request failed: {str(e)}"
            
            await self._log_request(
                agent_id=agent_id,
                request_method=method,
                request_path=path,
                response_status=502,
                duration_ms=duration_ms,
                target_url=target_url,
                error_message=error_msg
            )
            
            logger.error(f"Agent请求失败: {agent_id} {method} {path} - {error_msg}")
            
            return ProxyResponse(
                status_code=502,
                headers={"Content-Type": "application/json"},
                content=json.dumps({"error": error_msg}).encode(),
                from_cache=False
            )
    
    async def _log_request(
        self,
        agent_id: str,
        request_method: str,
        request_path: str,
        response_status: int,
        duration_ms: float,
        target_url: str,
        request_headers: Optional[Dict[str, str]] = None,
        response_headers: Optional[Dict[str, str]] = None,
        request_body_size: int = 0,
        response_body_size: int = 0,
        error_message: Optional[str] = None,
        retry_count: int = 0
    ):
        """记录请求日志到数据库"""
        try:
            async for db in get_db():
                log_repo = ProxyLogRepository(db)
                await log_repo.create_log(
                    agent_id=agent_id,
                    request_method=request_method,
                    request_path=request_path,
                    response_status=response_status,
                    duration_ms=duration_ms,
                    target_url=target_url,
                    request_headers=request_headers,
                    response_headers=response_headers,
                    request_body_size=request_body_size,
                    response_body_size=response_body_size,
                    error_message=error_message,
                    retry_count=retry_count
                )
                break
        except Exception as e:
            logger.error(f"记录请求日志失败: {e}")
    
    async def health_check_agent(self, agent_id: str) -> bool:
        """检查Agent健康状态"""
        config = await self.get_agent_config(agent_id)
        if not config or not config.health_check_enabled:
            return True
        
        health_url = config.health_check_url or urljoin(config.base_url, "/health")
        
        try:
            timeout = ClientTimeout(total=10)  # 健康检查使用较短超时
            async with self._session.get(health_url, timeout=timeout) as response:
                is_healthy = 200 <= response.status < 300
                
                # 更新健康状态
                async for db in get_db():
                    repo = AgentConfigRepository(db)
                    await repo.set_health_status(agent_id, is_healthy)
                    break
                
                return is_healthy
                
        except Exception as e:
            logger.warning(f"Agent健康检查失败: {agent_id} - {e}")
            
            # 标记为不健康
            async for db in get_db():
                repo = AgentConfigRepository(db)
                await repo.set_health_status(agent_id, False)
                break
            
            return False
    
    def invalidate_cache(self, agent_id: str):
        """使缓存失效"""
        self._agent_configs_cache.pop(agent_id, None)
        self._cache_expiry.pop(agent_id, None)
        logger.info(f"Agent配置缓存已清除: {agent_id}")


# 全局Agent代理服务实例
agent_proxy_service = AgentProxyService()
