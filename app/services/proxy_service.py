"""
通用正向代理服务
支持HTTP/HTTPS请求的透明代理转发，具备以下特性：
- 负载均衡和故障转移
- 健康检查机制  
- 智能缓存支持
- 流式传输
- 请求监控统计
- 高性能异步架构
"""

import asyncio
import aiohttp
import time
import hashlib
from typing import Optional, Dict, Any, List, AsyncGenerator
from urllib.parse import urljoin
from datetime import datetime, timedelta
from loguru import logger

from ..models.proxy import (
    ProxyConfig, ProxyTarget, ProxyRequest, ProxyResponse,
    LoadBalanceStrategy, ProxyMethod, TargetStatus
)
from ..core.config import settings


class UniversalProxyService:
    """
    通用正向代理服务
    
    特性：
    1. 多种负载均衡算法
    2. 自动健康检查
    3. 智能缓存机制
    4. 流式传输支持
    5. 请求监控统计
    6. 高性能异步架构
    """
    
    def __init__(self):
        self.configs: Dict[str, ProxyConfig] = {}
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.session: Optional[aiohttp.ClientSession] = None
        self.health_check_task: Optional[asyncio.Task] = None
        self.cache_cleanup_task: Optional[asyncio.Task] = None
        
    async def initialize(self) -> None:
        """初始化代理服务"""
        # 创建HTTP会话
        connector = aiohttp.TCPConnector(
            limit=settings.MAX_CONNECTIONS,
            limit_per_host=settings.MAX_CONNECTIONS_PER_HOST
        )
        
        timeout = aiohttp.ClientTimeout(total=settings.CONNECTION_TIMEOUT)
        self.session = aiohttp.ClientSession(
            connector=connector,
            timeout=timeout
        )
        
        # 启动后台任务
        await self._start_background_tasks()
        
        logger.info("通用代理服务初始化完成")
    
    async def cleanup(self) -> None:
        """清理资源"""
        # 停止后台任务
        if self.health_check_task:
            self.health_check_task.cancel()
        if self.cache_cleanup_task:
            self.cache_cleanup_task.cancel()
            
        # 关闭HTTP会话
        if self.session:
            await self.session.close()
            
        logger.info("通用代理服务已清理")
    
    async def create_config(self, config_data: Dict[str, Any]) -> ProxyConfig:
        """创建代理配置"""
        # 转换目标服务器数据
        targets = []
        for target_data in config_data["targets"]:
            target = ProxyTarget(
                url=str(target_data["url"]),
                weight=target_data.get("weight", 1),
                max_connections=target_data.get("max_connections", 100),
                health_check_url=str(target_data["health_check_url"]) if target_data.get("health_check_url") else None
            )
            targets.append(target)
        
        # 创建配置对象
        config = ProxyConfig(
            name=config_data["name"],
            targets=targets,
            load_balance_strategy=LoadBalanceStrategy(config_data.get("load_balance_strategy", "round_robin")),
            enable_caching=config_data.get("enable_caching", False),
            cache_ttl=config_data.get("cache_ttl", settings.DEFAULT_CACHE_TTL),
            health_check_interval=config_data.get("health_check_interval", settings.DEFAULT_HEALTH_CHECK_INTERVAL),
            max_retries=config_data.get("max_retries", settings.DEFAULT_MAX_RETRIES),
            timeout=config_data.get("timeout", settings.DEFAULT_TIMEOUT),
            # 添加API key和headers字段
            api_key=config_data.get("api_key"),
            headers=config_data.get("headers")
        )
        
        # 存储配置
        self.configs[config.name] = config
        
        # 初始健康检查
        await self._health_check_config(config)
        
        logger.info(f"创建代理配置: {config.name}")
        return config
    
    async def get_config(self, name: str) -> Optional[ProxyConfig]:
        """获取代理配置"""
        return self.configs.get(name)
    
    async def list_configs(self) -> List[ProxyConfig]:
        """获取所有代理配置"""
        return list(self.configs.values())
    
    async def update_config(self, name: str, config_data: Dict[str, Any]) -> Optional[ProxyConfig]:
        """更新代理配置"""
        if name not in self.configs:
            return None
            
        # 更新配置
        config = self.configs[name]
        for key, value in config_data.items():
            if hasattr(config, key):
                setattr(config, key, value)
        
        config.updated_at = datetime.now()
        logger.info(f"更新代理配置: {name}")
        return config
    
    async def delete_config(self, name: str) -> bool:
        """删除代理配置"""
        if name in self.configs:
            del self.configs[name]
            # 清理相关缓存
            if name in self.cache:
                del self.cache[name]
            logger.info(f"删除代理配置: {name}")
            return True
        return False
    
    async def forward_request(
        self,
        config_name: str,
        method: str,
        path: str,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, Any]] = None,
        body: Optional[bytes] = None
    ) -> ProxyResponse:
        """转发HTTP请求"""
        config = self.configs.get(config_name)
        if not config:
            return ProxyResponse(
                status_code=404,
                headers={},
                content=b'{"error": "Proxy config not found"}'
            )
        
        # 创建请求对象
        request = ProxyRequest(
            method=ProxyMethod(method.upper()),
            path=path,
            headers=headers or {},
            params=params or {},
            body=body
        )
        
        # 检查缓存
        if config.enable_caching and request.method == ProxyMethod.GET:
            cached_response = await self._get_cached_response(config_name, request)
            if cached_response:
                config.cached_requests += 1
                return cached_response
        
        # 执行请求
        response = await self._execute_request(config, request)
        
        # 缓存响应
        if (config.enable_caching and 
            request.method == ProxyMethod.GET and 
            200 <= response.status_code < 300):
            await self._cache_response(config_name, request, response)
        
        # 更新统计
        config.total_requests += 1
        if 200 <= response.status_code < 400:
            config.successful_requests += 1
        else:
            config.failed_requests += 1
        
        return response
    
    async def forward_stream_request(
        self,
        config_name: str,
        method: str,
        path: str,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, Any]] = None,
        body: Optional[bytes] = None
    ) -> AsyncGenerator[bytes, None]:
        """转发流式HTTP请求"""
        config = self.configs.get(config_name)
        if not config:
            yield b'data: {"error": "Proxy config not found"}\n\n'
            return
        
        request = ProxyRequest(
            method=ProxyMethod(method.upper()),
            path=path,
            headers=headers or {},
            params=params or {},
            body=body
        )
        
        async for chunk in self._execute_stream_request(config, request):
            yield chunk
    
    async def health_check(self, config_name: str) -> Dict[str, Any]:
        """手动触发健康检查"""
        config = self.configs.get(config_name)
        if not config:
            return {"error": "Proxy config not found"}
        
        await self._health_check_config(config)
        
        return {
            "config_name": config_name,
            "targets": [
                {
                    "url": target.url,
                    "status": target.status.value,
                    "last_check": target.last_health_check.isoformat() if target.last_health_check else None
                }
                for target in config.targets
            ],
            "checked_at": datetime.now().isoformat()
        }
    
    async def get_stats(self, config_name: str) -> Dict[str, Any]:
        """获取代理统计信息"""
        config = self.configs.get(config_name)
        if not config:
            return {"error": "Proxy config not found"}
        
        # 计算平均响应时间
        total_response_time = 0.0
        total_requests = 0
        for target in config.targets:
            if target.response_times:
                total_response_time += sum(target.response_times)
                total_requests += len(target.response_times)
        
        average_response_time = total_response_time / total_requests if total_requests > 0 else 0.0
        
        # 计算正常运行时间
        uptime_seconds = int((datetime.now() - config.created_at).total_seconds())
        
        return {
            "config_name": config_name,
            "total_requests": config.total_requests,
            "successful_requests": config.successful_requests,
            "failed_requests": config.failed_requests,
            "cached_requests": config.cached_requests,
            "average_response_time": round(average_response_time, 3),
            "targets_status": [
                {
                    "url": target.url,
                    "status": target.status.value,
                    "active_connections": target.active_connections,
                    "total_requests": target.total_requests,
                    "failed_requests": target.failed_requests,
                    "average_response_time": round(target.average_response_time, 3)
                }
                for target in config.targets
            ],
            "uptime_seconds": uptime_seconds
        }
    
    async def _execute_request(self, config: ProxyConfig, request: ProxyRequest) -> ProxyResponse:
        """执行HTTP请求"""
        for attempt in range(config.max_retries + 1):
            target = config.get_next_target()
            if not target:
                return ProxyResponse(
                    status_code=503,
                    headers={},
                    content=b'{"error": "No healthy targets available"}'
                )
            
            try:
                target.active_connections += 1
                start_time = time.time()
                
                url = urljoin(target.url, request.path.lstrip('/'))
                
                # 清理请求头部，移除可能导致冲突的头部（不区分大小写）
                clean_request_headers = dict(request.headers)
                headers_to_remove = ["host", "content-length", "transfer-encoding", "content-encoding", "connection"]
                for header_name in list(clean_request_headers.keys()):
                    if header_name.lower() in headers_to_remove:
                        clean_request_headers.pop(header_name, None)
                
                async with self.session.request(
                    method=request.method.value,
                    url=url,
                    headers=clean_request_headers,
                    params=request.params,
                    data=request.body,
                    timeout=aiohttp.ClientTimeout(total=config.timeout)
                ) as response:
                    content = await response.read()
                    response_time = time.time() - start_time
                    
                    # 记录响应时间
                    target.add_response_time(response_time)
                    target.total_requests += 1
                    
                    # 清理响应头部，移除可能冲突的头部（不区分大小写）
                    clean_headers = dict(response.headers)
                    headers_to_remove = ["content-length", "transfer-encoding", "content-encoding", "connection"]
                    for header_name in list(clean_headers.keys()):
                        if header_name.lower() in headers_to_remove:
                            clean_headers.pop(header_name, None)
                    
                    return ProxyResponse(
                        status_code=response.status,
                        headers=clean_headers,
                        content=content,
                        response_time=response_time
                    )
                    
            except Exception as e:
                target.failed_requests += 1
                logger.warning(f"请求失败 {target.url}: {str(e)}")
                
                if attempt == config.max_retries:
                    return ProxyResponse(
                        status_code=502,
                        headers={},
                        content=f'{{"error": "Request failed: {str(e)}"}}'.encode()
                    )
                
                # 等待重试
                await asyncio.sleep(0.5 * (attempt + 1))
                
            finally:
                target.active_connections = max(0, target.active_connections - 1)
        
        return ProxyResponse(
            status_code=502,
            headers={},
            content=b'{"error": "All retry attempts failed"}'
        )
    
    async def _execute_stream_request(
        self, 
        config: ProxyConfig, 
        request: ProxyRequest
    ) -> AsyncGenerator[bytes, None]:
        """执行流式HTTP请求"""
        target = config.get_next_target()
        if not target:
            yield b'data: {"error": "No healthy targets available"}\n\n'
            return
        
        try:
            target.active_connections += 1
            url = urljoin(target.url, request.path.lstrip('/'))
            
            # 清理请求头部，移除可能导致冲突的头部（不区分大小写）
            clean_request_headers = dict(request.headers)
            headers_to_remove = ["host", "content-length", "transfer-encoding", "content-encoding", "connection"]
            for header_name in list(clean_request_headers.keys()):
                if header_name.lower() in headers_to_remove:
                    clean_request_headers.pop(header_name, None)
            
            async with self.session.request(
                method=request.method.value,
                url=url,
                headers=clean_request_headers,
                params=request.params,
                data=request.body,
                timeout=aiohttp.ClientTimeout(total=config.timeout)
            ) as response:
                async for chunk in response.content.iter_chunked(8192):
                    yield chunk
                    
        except Exception as e:
            logger.error(f"流式请求失败 {target.url}: {str(e)}")
            yield f'data: {{"error": "Stream request failed: {str(e)}"}}\n\n'.encode()
        finally:
            target.active_connections = max(0, target.active_connections - 1)
    
    async def _get_cached_response(
        self, 
        config_name: str, 
        request: ProxyRequest
    ) -> Optional[ProxyResponse]:
        """获取缓存的响应"""
        cache_key = request.get_cache_key()
        config_cache = self.cache.get(config_name, {})
        
        if cache_key in config_cache:
            cached_data = config_cache[cache_key]
            if datetime.now() < cached_data["expires_at"]:
                response = cached_data["response"]
                response.from_cache = True
                return response
            else:
                # 清理过期缓存
                del config_cache[cache_key]
        
        return None
    
    async def _cache_response(
        self, 
        config_name: str, 
        request: ProxyRequest, 
        response: ProxyResponse
    ) -> None:
        """缓存响应"""
        if config_name not in self.cache:
            self.cache[config_name] = {}
        
        cache_key = request.get_cache_key()
        config = self.configs[config_name]
        expires_at = datetime.now() + timedelta(seconds=config.cache_ttl)
        
        self.cache[config_name][cache_key] = {
            "response": response,
            "expires_at": expires_at
        }
        
        # 限制缓存大小
        if len(self.cache[config_name]) > settings.CACHE_SIZE:
            # 删除最旧的缓存项
            oldest_key = min(
                self.cache[config_name].keys(),
                key=lambda k: self.cache[config_name][k]["expires_at"]
            )
            del self.cache[config_name][oldest_key]
    
    async def _health_check_config(self, config: ProxyConfig) -> None:
        """对配置中的所有目标进行健康检查"""
        tasks = [self._health_check_target(target) for target in config.targets]
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
    
    async def _health_check_target(self, target: ProxyTarget) -> None:
        """对单个目标进行健康检查"""
        try:
            check_url = target.health_check_url or target.url
            
            async with self.session.get(
                check_url,
                timeout=aiohttp.ClientTimeout(total=5.0)
            ) as response:
                target.status = TargetStatus.HEALTHY if response.status < 500 else TargetStatus.UNHEALTHY
                target.last_health_check = datetime.now()
                
        except Exception as e:
            logger.debug(f"健康检查失败 {target.url}: {str(e)}")
            target.status = TargetStatus.UNHEALTHY
            target.last_health_check = datetime.now()
    
    async def _start_background_tasks(self) -> None:
        """启动后台任务"""
        # 启动健康检查任务
        self.health_check_task = asyncio.create_task(self._health_check_loop())
        
        # 启动缓存清理任务
        self.cache_cleanup_task = asyncio.create_task(self._cache_cleanup_loop())
        
        logger.info("后台任务已启动")
    
    async def _health_check_loop(self) -> None:
        """健康检查循环"""
        while True:
            try:
                for config in self.configs.values():
                    await self._health_check_config(config)
                await asyncio.sleep(settings.DEFAULT_HEALTH_CHECK_INTERVAL)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"健康检查循环错误: {str(e)}")
                await asyncio.sleep(settings.DEFAULT_HEALTH_CHECK_INTERVAL)
    
    async def _cache_cleanup_loop(self) -> None:
        """缓存清理循环"""
        while True:
            try:
                await self._cleanup_expired_cache()
                await asyncio.sleep(settings.CACHE_CLEANUP_INTERVAL)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"缓存清理循环错误: {str(e)}")
                await asyncio.sleep(settings.CACHE_CLEANUP_INTERVAL)
    
    async def _cleanup_expired_cache(self) -> None:
        """清理过期的缓存项"""
        now = datetime.now()
        
        for config_name, config_cache in self.cache.items():
            expired_keys = [
                key for key, data in config_cache.items()
                if now >= data["expires_at"]
            ]
            
            for key in expired_keys:
                del config_cache[key]
            
            if expired_keys:
                logger.debug(f"清理了 {len(expired_keys)} 个过期缓存项")


# 全局代理服务实例
proxy_service = UniversalProxyService()
