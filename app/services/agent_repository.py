"""
Agent配置数据访问层
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, or_
from sqlalchemy.orm import selectinload
from datetime import datetime
import json

from ..models.database import AgentConfig, ProxyLog
from ..models.proxy import ProxyConfigCreate, ProxyConfigUpdate


class AgentConfigRepository:
    """Agent配置数据访问层"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, config_data: ProxyConfigCreate, created_by: Optional[str] = None) -> AgentConfig:
        """创建新的Agent配置"""
        db_config = AgentConfig(
            agent_id=config_data.agent_id,
            name=config_data.name,
            description=config_data.description,
            api_key=config_data.api_key,
            base_url=str(config_data.base_url),
            timeout=config_data.timeout,
            max_retries=config_data.max_retries,
            cache_ttl=config_data.cache_ttl,
            weight=config_data.weight,
            max_connections=config_data.max_connections,
            health_check_enabled=config_data.health_check_enabled,
            health_check_url=str(config_data.health_check_url) if config_data.health_check_url else None,
            health_check_interval=config_data.health_check_interval,
            is_active=config_data.is_active,
            created_by=created_by,
        )
        
        # 设置自定义头部和配置
        if config_data.custom_headers:
            db_config.set_custom_headers(config_data.custom_headers)
        if config_data.custom_config:
            db_config.set_custom_config(config_data.custom_config)
        
        self.session.add(db_config)
        await self.session.flush()
        await self.session.refresh(db_config)
        return db_config
    
    async def get_by_agent_id(self, agent_id: str) -> Optional[AgentConfig]:
        """根据agent_id获取配置"""
        stmt = select(AgentConfig).where(AgentConfig.agent_id == agent_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_by_id(self, config_id: int) -> Optional[AgentConfig]:
        """根据ID获取配置"""
        stmt = select(AgentConfig).where(AgentConfig.id == config_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_all(self, skip: int = 0, limit: int = 100, active_only: bool = False) -> List[AgentConfig]:
        """获取所有配置"""
        stmt = select(AgentConfig)
        
        if active_only:
            stmt = stmt.where(AgentConfig.is_active == True)
        
        stmt = stmt.offset(skip).limit(limit).order_by(AgentConfig.created_at.desc())
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def search(self, query: str, skip: int = 0, limit: int = 100) -> List[AgentConfig]:
        """搜索配置"""
        stmt = select(AgentConfig).where(
            or_(
                AgentConfig.agent_id.ilike(f"%{query}%"),
                AgentConfig.name.ilike(f"%{query}%"),
                AgentConfig.description.ilike(f"%{query}%"),
                AgentConfig.base_url.ilike(f"%{query}%")
            )
        ).offset(skip).limit(limit).order_by(AgentConfig.created_at.desc())
        
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def update(self, agent_id: str, config_data: ProxyConfigUpdate, updated_by: Optional[str] = None) -> Optional[AgentConfig]:
        """更新Agent配置"""
        db_config = await self.get_by_agent_id(agent_id)
        if not db_config:
            return None
        
        # 更新字段
        update_data = config_data.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            if field == "base_url" and value is not None:
                setattr(db_config, field, str(value))
            elif field == "health_check_url" and value is not None:
                setattr(db_config, field, str(value))
            elif field == "custom_headers" and value is not None:
                db_config.set_custom_headers(value)
            elif field == "custom_config" and value is not None:
                db_config.set_custom_config(value)
            elif hasattr(db_config, field):
                setattr(db_config, field, value)
        
        db_config.updated_by = updated_by
        db_config.updated_at = datetime.utcnow()
        
        await self.session.flush()
        await self.session.refresh(db_config)
        return db_config
    
    async def delete(self, agent_id: str) -> bool:
        """删除Agent配置"""
        stmt = delete(AgentConfig).where(AgentConfig.agent_id == agent_id)
        result = await self.session.execute(stmt)
        return result.rowcount > 0
    
    async def set_health_status(self, agent_id: str, is_healthy: bool) -> bool:
        """设置健康状态"""
        stmt = update(AgentConfig).where(
            AgentConfig.agent_id == agent_id
        ).values(
            is_healthy=is_healthy,
            last_health_check=datetime.utcnow()
        )
        result = await self.session.execute(stmt)
        return result.rowcount > 0
    
    async def get_healthy_configs(self) -> List[AgentConfig]:
        """获取所有健康的配置"""
        stmt = select(AgentConfig).where(
            AgentConfig.is_active == True,
            AgentConfig.is_healthy == True
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class ProxyLogRepository:
    """代理日志数据访问层"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create_log(
        self,
        agent_id: Optional[str],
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
    ) -> ProxyLog:
        """创建代理日志"""
        log_entry = ProxyLog(
            agent_id=agent_id,
            request_method=request_method,
            request_path=request_path,
            request_headers=json.dumps(request_headers) if request_headers else None,
            request_body_size=request_body_size,
            response_status=response_status,
            response_headers=json.dumps(response_headers) if response_headers else None,
            response_body_size=response_body_size,
            duration_ms=duration_ms,
            target_url=target_url,
            error_message=error_message,
            retry_count=retry_count,
        )
        
        self.session.add(log_entry)
        await self.session.flush()
        return log_entry
    
    async def get_logs(
        self,
        agent_id: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> List[ProxyLog]:
        """获取代理日志"""
        stmt = select(ProxyLog)
        
        if agent_id:
            stmt = stmt.where(ProxyLog.agent_id == agent_id)
        
        if start_time:
            stmt = stmt.where(ProxyLog.timestamp >= start_time)
        
        if end_time:
            stmt = stmt.where(ProxyLog.timestamp <= end_time)
        
        stmt = stmt.offset(skip).limit(limit).order_by(ProxyLog.timestamp.desc())
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def get_stats(self, agent_id: Optional[str] = None, hours: int = 24) -> Dict[str, Any]:
        """获取统计信息"""
        # 这里可以添加复杂的统计查询
        # 暂时返回基本信息
        stmt = select(ProxyLog)
        if agent_id:
            stmt = stmt.where(ProxyLog.agent_id == agent_id)
        
        result = await self.session.execute(stmt)
        logs = list(result.scalars().all())
        
        total_requests = len(logs)
        success_requests = len([log for log in logs if 200 <= log.response_status < 300])
        error_requests = total_requests - success_requests
        
        avg_duration = sum(log.duration_ms for log in logs) / total_requests if total_requests > 0 else 0
        
        return {
            "total_requests": total_requests,
            "success_requests": success_requests,
            "error_requests": error_requests,
            "success_rate": (success_requests / total_requests * 100) if total_requests > 0 else 0,
            "average_duration_ms": avg_duration,
        }
