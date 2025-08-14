#!/usr/bin/env python3
"""
数据库初始化脚本 - 适配hr_recruitment数据库
"""

import asyncio
import asyncpg
import os
from pathlib import Path
from datetime import datetime

# 添加项目根目录到Python路径
import sys
sys.path.append(str(Path(__file__).parent))

from app.core.config import settings
from app.models.database import Base, AgentConfig
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker


async def create_database_if_not_exists():
    """创建数据库（如果不存在）"""
    try:
        # 尝试连接到hr_recruitment数据库
        conn = await asyncpg.connect(
            host=settings.POSTGRES_SERVER,
            port=settings.POSTGRES_PORT,
            user=settings.POSTGRES_USER,
            password=settings.POSTGRES_PASSWORD,
            database=settings.POSTGRES_DB
        )
        await conn.close()
        print(f"数据库 {settings.POSTGRES_DB} 已存在")
        return True
    except asyncpg.InvalidCatalogNameError:
        print(f"数据库 {settings.POSTGRES_DB} 不存在，尝试创建...")
        try:
            # 连接到默认数据库来创建新数据库
            conn = await asyncpg.connect(
                host=settings.POSTGRES_SERVER,
                port=settings.POSTGRES_PORT,
                user=settings.POSTGRES_USER,
                password=settings.POSTGRES_PASSWORD,
                database="postgres"
            )
            await conn.execute(f'CREATE DATABASE "{settings.POSTGRES_DB}"')
            await conn.close()
            print(f"数据库 {settings.POSTGRES_DB} 创建成功")
            return True
        except Exception as e:
            print(f"创建数据库失败: {e}")
            return False
    except Exception as e:
        print(f"连接数据库失败: {e}")
        return False


async def create_tables():
    """创建表结构"""
    try:
        engine = create_async_engine(settings.DATABASE_URL, echo=True)
        
        async with engine.begin() as conn:
            # 创建所有表
            await conn.run_sync(Base.metadata.create_all)
        
        await engine.dispose()
        print("数据表创建成功")
        return True
    except Exception as e:
        print(f"创建表失败: {e}")
        return False


async def insert_default_agent_configs():
    """插入默认的Agent配置"""
    try:
        from sqlalchemy import text
        
        engine = create_async_engine(settings.DATABASE_URL, echo=False)
        async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        
        async with async_session() as session:
            # 检查是否已有配置
            result = await session.execute(text("SELECT COUNT(*) FROM agent_configs"))
            count = result.scalar()
            
            if count > 0:
                print("Agent配置已存在，跳过初始化")
                await engine.dispose()
                return True
            
            # 插入默认配置
            for agent_id, config in settings.LEGACY_AGENT_CONFIGS.items():
                agent_config = AgentConfig(
                    agent_id=agent_id,
                    name=f"Agent {agent_id[:8]}",
                    base_url=config["base_url"],
                    api_key=config["api_key"],
                    is_active=True,
                    timeout=settings.DEFAULT_TIMEOUT,
                    max_retries=settings.DEFAULT_MAX_RETRIES,
                    cache_ttl=settings.DEFAULT_CACHE_TTL,
                    health_check_interval=settings.DEFAULT_HEALTH_CHECK_INTERVAL,
                    description="从配置文件迁移的Agent配置",
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow()
                )
                session.add(agent_config)
            
            await session.commit()
            print(f"成功插入 {len(settings.LEGACY_AGENT_CONFIGS)} 个默认Agent配置")
        
        await engine.dispose()
        return True
    except Exception as e:
        print(f"插入默认配置失败: {e}")
        return False


async def verify_setup():
    """验证数据库设置"""
    try:
        from sqlalchemy import text
        
        engine = create_async_engine(settings.DATABASE_URL, echo=False)
        async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        
        async with async_session() as session:
            # 检查agent_configs表
            result = await session.execute(text("SELECT COUNT(*) FROM agent_configs"))
            agent_count = result.scalar()
            
            # 检查proxy_logs表
            result = await session.execute(text("SELECT COUNT(*) FROM proxy_logs"))
            log_count = result.scalar()
            
            print(f"验证结果:")
            print(f"- agent_configs表: {agent_count} 条记录")
            print(f"- proxy_logs表: {log_count} 条记录")
        
        await engine.dispose()
        return True
    except Exception as e:
        print(f"验证失败: {e}")
        return False


async def main():
    """主函数"""
    print("=== hr_recruitment数据库初始化 ===")
    print(f"数据库配置:")
    print(f"- 服务器: {settings.POSTGRES_SERVER}:{settings.POSTGRES_PORT}")
    print(f"- 数据库: {settings.POSTGRES_DB}")
    print(f"- 用户: {settings.POSTGRES_USER}")
    print(f"- 连接URL: {settings.DATABASE_URL}")
    print("=" * 50)
    
    # 步骤1: 创建数据库（如果不存在）
    print("步骤1: 检查/创建数据库...")
    if not await create_database_if_not_exists():
        print("数据库创建失败，退出")
        return False
    
    # 步骤2: 创建表结构
    print("\n步骤2: 创建数据表...")
    if not await create_tables():
        print("表创建失败，退出")
        return False
    
    # 步骤3: 插入默认配置
    print("\n步骤3: 插入默认Agent配置...")
    if not await insert_default_agent_configs():
        print("配置插入失败，退出")
        return False
    
    # 步骤4: 验证设置
    print("\n步骤4: 验证数据库设置...")
    if not await verify_setup():
        print("验证失败")
        return False
    
    print("\n=== 数据库初始化完成 ===")
    print("现在可以启动代理服务了！")
    return True


if __name__ == "__main__":
    asyncio.run(main())
