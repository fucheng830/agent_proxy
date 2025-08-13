"""
通用代理API路由
提供完整的代理配置和请求转发RESTful接口
"""

import os
from typing import Dict, Any, List
from fastapi import APIRouter, HTTPException, Request, Response, Depends
from fastapi.responses import StreamingResponse
from loguru import logger

from ..models.proxy import (
    ProxyConfigCreate, ProxyConfigResponse, ProxyStatsResponse,
    ProxyTargetResponse, TargetStatus
)
from ..services.proxy_service import proxy_service

router = APIRouter(tags=["Universal Proxy"])


def get_proxy_service():
    """获取代理服务实例"""
    return proxy_service


@router.post("/configs", response_model=ProxyConfigResponse, status_code=201)
async def create_proxy_config(
    config_data: ProxyConfigCreate,
    service = Depends(get_proxy_service)
):
    """
    创建代理配置
    
    - **name**: 配置名称，唯一标识
    - **targets**: 目标服务器列表
    - **load_balance_strategy**: 负载均衡策略
    - **enable_caching**: 是否启用缓存
    - **cache_ttl**: 缓存生存时间(秒)
    - **health_check_interval**: 健康检查间隔(秒)
    - **max_retries**: 最大重试次数
    - **timeout**: 请求超时时间(秒)
    """
    try:
        # 检查配置是否已存在
        existing_config = await service.get_config(config_data.name)
        if existing_config:
            raise HTTPException(status_code=409, detail=f"Proxy config '{config_data.name}' already exists")
        
        # 创建配置
        config = await service.create_config(config_data.dict())
        
        # 转换为响应模型
        response_data = ProxyConfigResponse(
            name=config.name,
            targets=[
                ProxyTargetResponse(
                    url=target.url,
                    weight=target.weight,
                    max_connections=target.max_connections,
                    health_check_url=target.health_check_url,
                    status=target.status,
                    active_connections=target.active_connections,
                    total_requests=target.total_requests,
                    failed_requests=target.failed_requests,
                    last_health_check=target.last_health_check
                )
                for target in config.targets
            ],
            load_balance_strategy=config.load_balance_strategy,
            enable_caching=config.enable_caching,
            cache_ttl=config.cache_ttl,
            health_check_interval=config.health_check_interval,
            max_retries=config.max_retries,
            timeout=config.timeout,
            created_at=config.created_at,
            updated_at=config.updated_at
        )
        
        logger.info(f"创建代理配置成功: {config_data.name}")
        return response_data
        
    except Exception as e:
        logger.error(f"创建代理配置失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create proxy config: {str(e)}")


@router.get("/configs", response_model=List[ProxyConfigResponse])
async def list_proxy_configs(service = Depends(get_proxy_service)):
    """
    获取所有代理配置列表
    """
    try:
        configs = await service.list_configs()
        
        response_data = []
        for config in configs:
            response_data.append(ProxyConfigResponse(
                name=config.name,
                targets=[
                    ProxyTargetResponse(
                        url=target.url,
                        weight=target.weight,
                        max_connections=target.max_connections,
                        health_check_url=target.health_check_url,
                        status=target.status,
                        active_connections=target.active_connections,
                        total_requests=target.total_requests,
                        failed_requests=target.failed_requests,
                        last_health_check=target.last_health_check
                    )
                    for target in config.targets
                ],
                load_balance_strategy=config.load_balance_strategy,
                enable_caching=config.enable_caching,
                cache_ttl=config.cache_ttl,
                health_check_interval=config.health_check_interval,
                max_retries=config.max_retries,
                timeout=config.timeout,
                created_at=config.created_at,
                updated_at=config.updated_at
            ))
        
        return response_data
        
    except Exception as e:
        logger.error(f"获取代理配置列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list proxy configs: {str(e)}")


@router.get("/configs/{config_name}", response_model=ProxyConfigResponse)
async def get_proxy_config(
    config_name: str,
    service = Depends(get_proxy_service)
):
    """
    获取指定的代理配置
    """
    try:
        config = await service.get_config(config_name)
        if not config:
            raise HTTPException(status_code=404, detail=f"Proxy config '{config_name}' not found")
        
        response_data = ProxyConfigResponse(
            name=config.name,
            targets=[
                ProxyTargetResponse(
                    url=target.url,
                    weight=target.weight,
                    max_connections=target.max_connections,
                    health_check_url=target.health_check_url,
                    status=target.status,
                    active_connections=target.active_connections,
                    total_requests=target.total_requests,
                    failed_requests=target.failed_requests,
                    last_health_check=target.last_health_check
                )
                for target in config.targets
            ],
            load_balance_strategy=config.load_balance_strategy,
            enable_caching=config.enable_caching,
            cache_ttl=config.cache_ttl,
            health_check_interval=config.health_check_interval,
            max_retries=config.max_retries,
            timeout=config.timeout,
            created_at=config.created_at,
            updated_at=config.updated_at
        )
        
        return response_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取代理配置失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get proxy config: {str(e)}")


@router.put("/configs/{config_name}", response_model=ProxyConfigResponse)
async def update_proxy_config(
    config_name: str,
    config_data: ProxyConfigCreate,
    service = Depends(get_proxy_service)
):
    """
    更新代理配置
    """
    try:
        config = await service.update_config(config_name, config_data.dict())
        if not config:
            raise HTTPException(status_code=404, detail=f"Proxy config '{config_name}' not found")
        
        response_data = ProxyConfigResponse(
            name=config.name,
            targets=[
                ProxyTargetResponse(
                    url=target.url,
                    weight=target.weight,
                    max_connections=target.max_connections,
                    health_check_url=target.health_check_url,
                    status=target.status,
                    active_connections=target.active_connections,
                    total_requests=target.total_requests,
                    failed_requests=target.failed_requests,
                    last_health_check=target.last_health_check
                )
                for target in config.targets
            ],
            load_balance_strategy=config.load_balance_strategy,
            enable_caching=config.enable_caching,
            cache_ttl=config.cache_ttl,
            health_check_interval=config.health_check_interval,
            max_retries=config.max_retries,
            timeout=config.timeout,
            created_at=config.created_at,
            updated_at=config.updated_at
        )
        
        logger.info(f"更新代理配置成功: {config_name}")
        return response_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新代理配置失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to update proxy config: {str(e)}")


@router.delete("/configs/{config_name}")
async def delete_proxy_config(
    config_name: str,
    service = Depends(get_proxy_service)
):
    """
    删除代理配置
    """
    try:
        success = await service.delete_config(config_name)
        if not success:
            raise HTTPException(status_code=404, detail=f"Proxy config '{config_name}' not found")
        
        logger.info(f"删除代理配置成功: {config_name}")
        return {"message": f"Proxy config '{config_name}' deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除代理配置失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete proxy config: {str(e)}")


@router.get("/{config_name}/stats", response_model=ProxyStatsResponse)
async def get_proxy_stats(
    config_name: str,
    service = Depends(get_proxy_service)
):
    """
    获取代理统计信息
    """
    try:
        stats = await service.get_stats(config_name)
        if "error" in stats:
            raise HTTPException(status_code=404, detail=stats["error"])
        
        return ProxyStatsResponse(**stats)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取代理统计失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get proxy stats: {str(e)}")


@router.post("/{config_name}/health-check")
async def trigger_health_check(
    config_name: str,
    service = Depends(get_proxy_service)
):
    """
    手动触发健康检查
    """
    try:
        result = await service.health_check(config_name)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        
        logger.info(f"健康检查完成: {config_name}")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"健康检查失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")


# Agent API 转发路由 - 处理特定格式的agent请求（必须在通用路由之前定义）
# 使用更具体的路径模式来避免与通用路由冲突
@router.post("/{agent_id}/v1/workflows/run")
async def forward_agent_workflow_post(
    agent_id: str,
    request: Request,
    service = Depends(get_proxy_service)
):
    """转发Agent工作流POST请求"""
    return await _forward_agent_workflow_internal(agent_id, request, service)

@router.get("/{agent_id}/v1/workflows/run") 
async def forward_agent_workflow_get(
    agent_id: str,
    request: Request,
    service = Depends(get_proxy_service)
):
    """转发Agent工作流GET请求"""
    return await _forward_agent_workflow_internal(agent_id, request, service)

@router.put("/{agent_id}/v1/workflows/run")
async def forward_agent_workflow_put(
    agent_id: str,
    request: Request,
    service = Depends(get_proxy_service)
):
    """转发Agent工作流PUT请求"""
    return await _forward_agent_workflow_internal(agent_id, request, service)

@router.patch("/{agent_id}/v1/workflows/run")
async def forward_agent_workflow_patch(
    agent_id: str,
    request: Request,
    service = Depends(get_proxy_service)
):
    """转发Agent工作流PATCH请求"""
    return await _forward_agent_workflow_internal(agent_id, request, service)

@router.delete("/{agent_id}/v1/workflows/run")
async def forward_agent_workflow_delete(
    agent_id: str,
    request: Request,
    service = Depends(get_proxy_service)
):
    """转发Agent工作流DELETE请求"""
    return await _forward_agent_workflow_internal(agent_id, request, service)

async def _forward_agent_workflow_internal(
    agent_id: str,
    request: Request,
    service
):
    """
    内部函数：转发Agent工作流请求
    
    将 /{agent_id}/v1/workflows/run 转发到配置的目标服务器
    自动添加认证头和处理路径转换
    """
    try:
        logger.info(f"🎯 Agent路由被调用: agent_id={agent_id}, path={request.url.path}")
        from ..core.config import settings
        
        # 获取或创建agent配置
        config_name = f"agent_{agent_id}"
        config = await service.get_config(config_name)
        if not config:
            raise HTTPException(status_code=404, detail=f"Agent config '{config_name}' not found")
        # 获取请求信息
        method = request.method
        headers = dict(request.headers)
        params = dict(request.query_params)
        
        # 获取请求体
        body = None
        if method in ["POST", "PUT", "PATCH"]:
            body = await request.body()
        
        # 移除不需要转发的头部（不区分大小写）
        headers_to_remove = ["host", "content-length", "transfer-encoding", "content-encoding", "connection"]
        for header_name in list(headers.keys()):
            if header_name.lower() in headers_to_remove:
                headers.pop(header_name, None)
        
        # 添加认证头 - 从配置中获取API key
        if config.api_key:
            headers["Authorization"] = f"Bearer {config.api_key}"
        else:
            # 回退：从环境变量或设置中获取API key
            agent_config = settings.AGENT_CONFIGS.get(agent_id)
            if agent_config:
                api_key = agent_config["api_key"]
            else:
                api_key = os.getenv(f"AGENT_{agent_id.upper().replace('-', '_')}_API_KEY")
            
            if api_key:
                headers["Authorization"] = f"Bearer {api_key}"
        
        # 转换路径 - 从 /{agent_id}/v1/workflows/run 到 /v1/workflows/run
        target_path = "/v1/workflows/run"
        
        # 转发请求
        response = await service.forward_request(
            config_name=config_name,
            method=method,
            path=target_path,
            headers=headers,
            params=params,
            body=body
        )
        
        logger.info(f"Agent工作流请求转发成功: {agent_id} -> {target_path} (状态码: {response.status_code})")
        
        # 处理响应头 - 与通用路由保持一致（不区分大小写）
        response_headers = response.headers.copy()
        # 移除可能导致问题的响应头
        headers_to_remove = ["content-encoding", "transfer-encoding", "content-length", "connection"]
        for header_name in list(response_headers.keys()):
            if header_name.lower() in headers_to_remove:
                response_headers.pop(header_name, None)
        
        # 添加缓存标识
        if response.from_cache:
            response_headers["X-Cache"] = "HIT"
        else:
            response_headers["X-Cache"] = "MISS"
        
        return Response(
            content=response.content,
            status_code=response.status_code,
            headers=response_headers,
            media_type="application/json" if response.headers.get("content-type", "").startswith("application/json") else None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Agent工作流请求转发失败: {str(e)}")
        raise HTTPException(status_code=502, detail=f"Agent workflow request forwarding failed: {str(e)}")


# 通用请求转发路由（必须在特定路由之后定义）
@router.api_route("/{config_name}/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"])
async def forward_request(
    config_name: str,
    path: str,
    request: Request,
    service = Depends(get_proxy_service)
):
    """
    转发HTTP请求到配置的目标服务器
    
    支持所有HTTP方法和完整的请求/响应处理
    """
    try:
        logger.info(f"🔄 通用路由被调用: config_name={config_name}, path={path}, url={request.url.path}")
        # 获取请求信息
        method = request.method
        headers = dict(request.headers)
        params = dict(request.query_params)
        
        # 获取请求体
        body = None
        if method in ["POST", "PUT", "PATCH"]:
            body = await request.body()
        
        # 移除不需要转发的头部（不区分大小写）
        headers_to_remove = ["host", "content-length", "transfer-encoding", "content-encoding", "connection"]
        for header_name in list(headers.keys()):
            if header_name.lower() in headers_to_remove:
                headers.pop(header_name, None)
        
        # 转发请求
        response = await service.forward_request(
            config_name=config_name,
            method=method,
            path=path,
            headers=headers,
            params=params,
            body=body
        )
        
        # 处理响应头（不区分大小写）
        response_headers = response.headers.copy()
        # 移除可能导致问题的响应头
        headers_to_remove = ["content-encoding", "transfer-encoding", "content-length", "connection"]
        for header_name in list(response_headers.keys()):
            if header_name.lower() in headers_to_remove:
                response_headers.pop(header_name, None)
        
        # 添加缓存标识
        if response.from_cache:
            response_headers["X-Cache"] = "HIT"
        else:
            response_headers["X-Cache"] = "MISS"
        
        return Response(
            content=response.content,
            status_code=response.status_code,
            headers=response_headers,
            media_type="application/json" if response.headers.get("content-type", "").startswith("application/json") else None
        )
        
    except Exception as e:
        logger.error(f"请求转发失败: {str(e)}")
        raise HTTPException(status_code=502, detail=f"Request forwarding failed: {str(e)}")


@router.api_route("/{config_name}/stream/{path:path}", methods=["GET", "POST"])
async def forward_stream_request(
    config_name: str,
    path: str,
    request: Request,
    service = Depends(get_proxy_service)
):
    """
    转发流式HTTP请求
    
    支持Server-Sent Events和长连接数据流
    """
    try:
        # 获取请求信息
        method = request.method
        headers = dict(request.headers)
        params = dict(request.query_params)
        
        # 获取请求体
        body = None
        if method == "POST":
            body = await request.body()
        
        # 移除不需要转发的头部
        headers_to_remove = ["host", "content-length", "transfer-encoding"]
        for header in headers_to_remove:
            headers.pop(header, None)
        
        # 创建流式响应
        async def generate_stream():
            async for chunk in service.forward_stream_request(
                config_name=config_name,
                method=method,
                path=path,
                headers=headers,
                params=params,
                body=body
            ):
                yield chunk
        
        return StreamingResponse(
            generate_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"  # 禁用Nginx缓冲
            }
        )
        
    except Exception as e:
        logger.error(f"流式请求转发失败: {str(e)}")
        raise HTTPException(status_code=502, detail=f"Stream request forwarding failed: {str(e)}")


# 健康检查端点
@router.get("/health")
async def health_check():
    """
    代理服务健康检查
    """
    return {
        "status": "healthy",
        "service": "Universal Proxy",
        "timestamp": "2025-08-13T15:00:00Z"
    }
