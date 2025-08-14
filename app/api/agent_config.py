"""
Agent配置管理API路由
"""
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import get_db
from ..services.agent_repository import AgentConfigRepository, ProxyLogRepository
from ..services.agent_proxy_service import agent_proxy_service
from ..models.proxy import ProxyConfigCreate, ProxyConfigUpdate, ProxyConfigResponse
from ..models.database import AgentConfig

router = APIRouter(prefix="/agents", tags=["Agent Configuration"])


@router.post("", response_model=ProxyConfigResponse, status_code=201)
async def create_agent_config(
    config_data: ProxyConfigCreate,
    db: AsyncSession = Depends(get_db),
    created_by: Optional[str] = None
):
    """
    创建新的Agent配置
    
    - **agent_id**: Agent唯一标识符
    - **name**: 配置名称
    - **description**: 配置描述
    - **api_key**: API密钥
    - **base_url**: 目标服务器基础URL
    - **timeout**: 请求超时时间(秒)
    - **max_retries**: 最大重试次数
    - **cache_ttl**: 缓存TTL(秒)
    - **weight**: 负载均衡权重
    - **max_connections**: 最大连接数
    - **health_check_enabled**: 是否启用健康检查
    - **health_check_url**: 健康检查URL
    - **health_check_interval**: 健康检查间隔(秒)
    - **custom_headers**: 自定义请求头
    - **custom_config**: 自定义配置
    - **is_active**: 是否激活
    """
    repo = AgentConfigRepository(db)
    
    # 检查agent_id是否已存在
    existing = await repo.get_by_agent_id(config_data.agent_id)
    if existing:
        raise HTTPException(
            status_code=409, 
            detail=f"Agent with ID '{config_data.agent_id}' already exists"
        )
    
    # 创建配置
    db_config = await repo.create(config_data, created_by)
    
    # 清除缓存
    agent_proxy_service.invalidate_cache(config_data.agent_id)
    
    return ProxyConfigResponse.model_validate(db_config.to_dict())


@router.get("", response_model=List[ProxyConfigResponse])
async def list_agent_configs(
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(100, ge=1, le=1000, description="返回记录数限制"),
    active_only: bool = Query(False, description="仅返回激活的配置"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取Agent配置列表
    """
    repo = AgentConfigRepository(db)
    
    if search:
        configs = await repo.search(search, skip, limit)
    else:
        configs = await repo.get_all(skip, limit, active_only)
    
    return [ProxyConfigResponse.model_validate(config.to_dict()) for config in configs]


@router.get("/{agent_id}", response_model=ProxyConfigResponse)
async def get_agent_config(
    agent_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    获取指定Agent的配置
    """
    repo = AgentConfigRepository(db)
    config = await repo.get_by_agent_id(agent_id)
    
    if not config:
        raise HTTPException(
            status_code=404,
            detail=f"Agent with ID '{agent_id}' not found"
        )
    
    return ProxyConfigResponse.model_validate(config.to_dict())


@router.put("/{agent_id}", response_model=ProxyConfigResponse)
async def update_agent_config(
    agent_id: str,
    config_data: ProxyConfigUpdate,
    db: AsyncSession = Depends(get_db),
    updated_by: Optional[str] = None
):
    """
    更新Agent配置
    """
    repo = AgentConfigRepository(db)
    
    updated_config = await repo.update(agent_id, config_data, updated_by)
    if not updated_config:
        raise HTTPException(
            status_code=404,
            detail=f"Agent with ID '{agent_id}' not found"
        )
    
    # 清除缓存
    agent_proxy_service.invalidate_cache(agent_id)
    
    return ProxyConfigResponse.model_validate(updated_config.to_dict())


@router.delete("/{agent_id}")
async def delete_agent_config(
    agent_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    删除Agent配置
    """
    repo = AgentConfigRepository(db)
    
    success = await repo.delete(agent_id)
    if not success:
        raise HTTPException(
            status_code=404,
            detail=f"Agent with ID '{agent_id}' not found"
        )
    
    # 清除缓存
    agent_proxy_service.invalidate_cache(agent_id)
    
    return {"message": f"Agent '{agent_id}' deleted successfully"}


@router.post("/{agent_id}/health-check")
async def trigger_health_check(
    agent_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    触发Agent健康检查
    """
    repo = AgentConfigRepository(db)
    config = await repo.get_by_agent_id(agent_id)
    
    if not config:
        raise HTTPException(
            status_code=404,
            detail=f"Agent with ID '{agent_id}' not found"
        )
    
    # 执行健康检查
    is_healthy = await agent_proxy_service.health_check_agent(agent_id)
    
    return {
        "agent_id": agent_id,
        "is_healthy": is_healthy,
        "checked_at": config.last_health_check.isoformat() if config.last_health_check else None
    }


@router.get("/{agent_id}/stats")
async def get_agent_stats(
    agent_id: str,
    hours: int = Query(24, ge=1, le=168, description="统计时间范围(小时)"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取Agent统计信息
    """
    repo = AgentConfigRepository(db)
    config = await repo.get_by_agent_id(agent_id)
    
    if not config:
        raise HTTPException(
            status_code=404,
            detail=f"Agent with ID '{agent_id}' not found"
        )
    
    # 获取统计信息
    log_repo = ProxyLogRepository(db)
    stats = await log_repo.get_stats(agent_id, hours)
    
    return {
        "agent_id": agent_id,
        "agent_name": config.name,
        "is_active": config.is_active,
        "is_healthy": config.is_healthy,
        "last_health_check": config.last_health_check.isoformat() if config.last_health_check else None,
        "stats": stats
    }


@router.get("/{agent_id}/logs")
async def get_agent_logs(
    agent_id: str,
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(100, ge=1, le=1000, description="返回记录数限制"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取Agent请求日志
    """
    repo = AgentConfigRepository(db)
    config = await repo.get_by_agent_id(agent_id)
    
    if not config:
        raise HTTPException(
            status_code=404,
            detail=f"Agent with ID '{agent_id}' not found"
        )
    
    # 获取日志
    log_repo = ProxyLogRepository(db)
    logs = await log_repo.get_logs(agent_id, skip, limit)
    
    return {
        "agent_id": agent_id,
        "logs": [log.to_dict() for log in logs],
        "total": len(logs)
    }


@router.post("/{agent_id}/activate")
async def activate_agent(
    agent_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    激活Agent
    """
    repo = AgentConfigRepository(db)
    config = await repo.get_by_agent_id(agent_id)
    
    if not config:
        raise HTTPException(
            status_code=404,
            detail=f"Agent with ID '{agent_id}' not found"
        )
    
    if config.is_active:
        return {"message": f"Agent '{agent_id}' is already active"}
    
    # 激活Agent
    from ..models.proxy import ProxyConfigUpdate
    update_data = ProxyConfigUpdate(is_active=True)
    await repo.update(agent_id, update_data)
    
    # 清除缓存
    agent_proxy_service.invalidate_cache(agent_id)
    
    return {"message": f"Agent '{agent_id}' activated successfully"}


@router.post("/{agent_id}/deactivate")
async def deactivate_agent(
    agent_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    停用Agent
    """
    repo = AgentConfigRepository(db)
    config = await repo.get_by_agent_id(agent_id)
    
    if not config:
        raise HTTPException(
            status_code=404,
            detail=f"Agent with ID '{agent_id}' not found"
        )
    
    if not config.is_active:
        return {"message": f"Agent '{agent_id}' is already inactive"}
    
    # 停用Agent
    from ..models.proxy import ProxyConfigUpdate
    update_data = ProxyConfigUpdate(is_active=False)
    await repo.update(agent_id, update_data)
    
    # 清除缓存
    agent_proxy_service.invalidate_cache(agent_id)
    
    return {"message": f"Agent '{agent_id}' deactivated successfully"}
