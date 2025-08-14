"""
Universal HTTP Proxy Service
高性能通用HTTP代理服务主应用
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from loguru import logger

from .core.config import settings
from .core.database import init_database, close_database
from .services.proxy_service import proxy_service
from .services.agent_proxy_service import agent_proxy_service
from .api.proxy import router as proxy_router
from .api.agent_config import router as agent_config_router


# 确保日志目录存在
os.makedirs(os.path.dirname(settings.LOG_FILE), exist_ok=True)

# 配置日志
logger.add(
    settings.LOG_FILE,
    rotation="1 day",
    retention="30 days",
    level=settings.LOG_LEVEL,
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} - {message}"
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    logger.info("🚀 启动Universal HTTP Proxy Service")
    logger.info(f"📋 环境: {settings.LOG_LEVEL}")
    logger.info(f"🔗 监听地址: {settings.HOST}:{settings.PORT}")
    logger.info(f"🗄️ 数据库: {settings.DATABASE_URL}")
    
    try:
        # 初始化数据库
        logger.info("🔧 初始化数据库...")
        await init_database()
        logger.info("✅ 数据库初始化完成")
        
        # 初始化代理服务
        logger.info("🔧 初始化代理服务...")
        await proxy_service.initialize()
        logger.info("✅ 代理服务初始化完成")
        
        # 初始化Agent代理服务
        logger.info("🔧 初始化Agent代理服务...")
        await agent_proxy_service.start()
        logger.info("✅ Agent代理服务初始化完成")
        
        # 迁移传统配置到数据库
        await _migrate_legacy_configs()
        
        logger.info("🎯 应用启动完成，服务就绪")
        
        # 让出控制权，应用开始运行
        yield
        
    finally:
        # 关闭时执行
        logger.info("🛑 开始关闭服务...")
        
        try:
            # 关闭Agent代理服务
            await agent_proxy_service.close()
            logger.info("✅ Agent代理服务已关闭")
            
            # 关闭代理服务
            await proxy_service.cleanup()
            logger.info("✅ 代理服务已关闭")
            
            # 关闭数据库连接
            await close_database()
            logger.info("✅ 数据库连接已关闭")
            
        except Exception as e:
            logger.error(f"❌ 关闭服务时出错: {e}")
        
        logger.info("🎯 服务关闭完成")


async def _migrate_legacy_configs():
    """迁移传统配置到数据库"""
    try:
        if not settings.LEGACY_AGENT_CONFIGS:
            logger.info("📋 没有传统配置需要迁移")
            return
            
        from .core.database import get_db
        from .services.agent_repository import AgentConfigRepository
        from .models.proxy import ProxyConfigCreate
        
        migrated_count = 0
        
        async for db in get_db():
            repo = AgentConfigRepository(db)
            
            for agent_id, config_data in settings.LEGACY_AGENT_CONFIGS.items():
                # 检查是否已存在
                existing = await repo.get_by_agent_id(agent_id)
                if existing:
                    logger.info(f"📋 Agent配置已存在，跳过迁移: {agent_id}")
                    continue
                
                # 创建新配置
                new_config = ProxyConfigCreate(
                    agent_id=agent_id,
                    name=f"Legacy Agent {agent_id[:8]}",
                    description=f"Migrated from legacy configuration",
                    api_key=config_data["api_key"],
                    base_url=config_data["base_url"]
                )
                
                await repo.create(new_config, "system_migration")
                migrated_count += 1
                logger.info(f"📋 已迁移Agent配置: {agent_id}")
            
            break
        
        if migrated_count > 0:
            logger.info(f"✅ 传统配置迁移完成，共迁移 {migrated_count} 个配置")
        else:
            logger.info("📋 没有需要迁移的配置")
            
    except Exception as e:
        logger.error(f"❌ 传统配置迁移失败: {e}")


# 创建FastAPI应用实例
        
    except Exception as e:
        logger.error(f"❌ 启动失败: {str(e)}")
        raise
    finally:
        # 关闭时执行
        logger.info("🔄 正在关闭代理服务...")
        try:
            await proxy_service.cleanup()
            logger.info("✅ 代理服务已安全关闭")
        except Exception as e:
            logger.error(f"❌ 关闭时发生错误: {str(e)}")
        
        logger.info("👋 Universal HTTP Proxy Service 已关闭")


# 创建FastAPI应用
app = FastAPI(
    title="Universal HTTP Proxy Service",
    description="""
    高性能通用HTTP代理服务
    
    ## 特性
    
    * **PostgreSQL存储** - 持久化的Agent配置管理
    * **Agent API支持** - 专门的Agent工作流API代理
    * **多种负载均衡算法** - 轮询、加权轮询、最少连接、随机选择
    * **健康检查机制** - 自动监测后端服务状态
    * **智能缓存系统** - 可配置的请求缓存机制
    * **流式传输支持** - Server-Sent Events和大文件传输
    * **请求重试机制** - 智能故障重试
    * **监控统计** - 实时请求统计和性能监控
    * **高性能架构** - 基于FastAPI和aiohttp的异步架构
    
    ## 快速开始
    
    1. 创建Agent配置
    2. 发送请求到Agent API端点
    3. 查看统计信息和监控数据
    """,
    version="2.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# 添加中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(GZipMiddleware, minimum_size=1000)

# 注册路由
app.include_router(agent_config_router, prefix="/api")  # Agent配置管理API
app.include_router(proxy_router, prefix="/api")         # 通用代理API和Agent转发

# 健康检查端点
@app.get("/health")
async def health_check():
    """全局健康检查"""
    return {
        "status": "healthy",
        "service": "Universal HTTP Proxy Service",
        "timestamp": "2025-08-13T17:45:00Z"
    }

# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"全局异常处理: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc) if settings.LOG_LEVEL == "DEBUG" else "An unexpected error occurred"
        }
    )

# 根路径
@app.get("/")
async def root():
    """
    服务根路径
    """
    return {
        "service": "Universal HTTP Proxy Service",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "api": "/api/proxy"
    }

# 健康检查
@app.get("/health")
async def health_check():
    """
    服务健康检查
    """
    return {
        "status": "healthy",
        "service": "Universal HTTP Proxy Service",
        "version": "1.0.0"
    }

# 指标端点（用于监控）
@app.get("/metrics")
async def metrics():
    """
    Prometheus监控指标
    """
    if not settings.ENABLE_METRICS:
        return {"error": "Metrics disabled"}
    
    # 这里可以集成prometheus_client
    # 目前返回基本信息
    configs = await proxy_service.list_configs()
    
    total_requests = sum(config.total_requests for config in configs)
    total_configs = len(configs)
    
    return {
        "proxy_configs_total": total_configs,
        "proxy_requests_total": total_requests,
        "service_uptime_seconds": 0  # 可以实现更详细的指标
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True,
        log_level=settings.LOG_LEVEL.lower()
    )
