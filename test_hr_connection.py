#!/usr/bin/env python3
"""
快速测试hr_recruitment数据库连接
"""

import asyncio
import asyncpg
import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.append(str(Path(__file__).parent))

from app.core.config import settings


async def test_database_connection():
    """测试数据库连接"""
    print("=== 测试hr_recruitment数据库连接 ===")
    print(f"连接配置:")
    print(f"- 服务器: {settings.POSTGRES_SERVER}:{settings.POSTGRES_PORT}")
    print(f"- 数据库: {settings.POSTGRES_DB}")
    print(f"- 用户: {settings.POSTGRES_USER}")
    print(f"- URL: {settings.DATABASE_URL}")
    print("-" * 50)
    
    try:
        # 测试直接连接
        print("正在测试数据库连接...")
        conn = await asyncpg.connect(
            host=settings.POSTGRES_SERVER,
            port=settings.POSTGRES_PORT,
            user=settings.POSTGRES_USER,
            password=settings.POSTGRES_PASSWORD,
            database=settings.POSTGRES_DB
        )
        
        # 获取数据库版本
        version = await conn.fetchval('SELECT version()')
        print(f"✅ 数据库连接成功!")
        print(f"PostgreSQL版本: {version}")
        
        # 检查现有表
        tables = await conn.fetch("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
        """)
        
        print(f"\n现有表 ({len(tables)} 个):")
        for table in tables:
            print(f"  - {table['table_name']}")
        
        await conn.close()
        return True
        
    except asyncpg.InvalidCatalogNameError:
        print(f"❌ 数据库 '{settings.POSTGRES_DB}' 不存在")
        print("请运行 'python init_hr_db.py' 来初始化数据库")
        return False
        
    except asyncpg.InvalidPasswordError:
        print("❌ 数据库密码错误")
        return False
        
    except asyncpg.ConnectionFailedError as e:
        print(f"❌ 无法连接到数据库服务器: {e}")
        print("请确保PostgreSQL服务正在运行")
        return False
        
    except Exception as e:
        print(f"❌ 连接失败: {e}")
        return False


async def test_sqlalchemy_connection():
    """测试SQLAlchemy异步连接"""
    try:
        from sqlalchemy.ext.asyncio import create_async_engine
        from sqlalchemy import text
        
        print("\n正在测试SQLAlchemy连接...")
        engine = create_async_engine(settings.DATABASE_URL, echo=False)
        
        async with engine.begin() as conn:
            result = await conn.execute(text("SELECT 1 as test"))
            test_value = result.scalar()
            
        await engine.dispose()
        
        if test_value == 1:
            print("✅ SQLAlchemy连接成功!")
            return True
        else:
            print("❌ SQLAlchemy连接测试失败")
            return False
            
    except Exception as e:
        print(f"❌ SQLAlchemy连接失败: {e}")
        return False


async def main():
    """主测试函数"""
    # 测试基本连接
    basic_ok = await test_database_connection()
    
    if basic_ok:
        # 测试SQLAlchemy连接
        sqlalchemy_ok = await test_sqlalchemy_connection()
        
        if sqlalchemy_ok:
            print("\n🎉 所有连接测试通过!")
            print("可以运行以下命令:")
            print("1. python init_hr_db.py  # 初始化数据库")
            print("2. python -m uvicorn app.main:app --reload  # 启动服务")
        else:
            print("\n⚠️ SQLAlchemy连接失败")
    else:
        print("\n❌ 基本连接失败，请检查数据库配置")


if __name__ == "__main__":
    asyncio.run(main())
