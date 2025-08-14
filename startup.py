#!/usr/bin/env python3
"""
启动脚本 - 自动设置PostgreSQL并启动代理服务
"""

import asyncio
import subprocess
import sys
import time
import os
from pathlib import Path

async def check_postgres_connection():
    """检查PostgreSQL连接"""
    try:
        import asyncpg
        conn = await asyncpg.connect(
            host="localhost",
            port=5432,
            user="proxy_user",
            password="proxy_pass",
            database="proxy_db"
        )
        await conn.close()
        return True
    except Exception as e:
        print(f"PostgreSQL连接失败: {e}")
        return False

def start_postgres():
    """启动PostgreSQL Docker容器"""
    print("启动PostgreSQL Docker容器...")
    try:
        # 检查Docker是否运行
        result = subprocess.run(["docker", "ps"], capture_output=True, text=True)
        if result.returncode != 0:
            print("错误: Docker未运行，请先启动Docker")
            return False
            
        # 启动PostgreSQL容器
        result = subprocess.run([
            "docker-compose", 
            "-f", "docker-compose.postgres.yml", 
            "up", "-d"
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"启动PostgreSQL失败: {result.stderr}")
            return False
            
        print("PostgreSQL容器启动成功，等待数据库初始化...")
        return True
    except Exception as e:
        print(f"启动PostgreSQL时出错: {e}")
        return False

def wait_for_postgres():
    """等待PostgreSQL就绪"""
    print("等待PostgreSQL就绪...")
    max_retries = 30
    for i in range(max_retries):
        try:
            result = subprocess.run([
                "docker", "exec", "proxy_postgres", 
                "pg_isready", "-U", "postgres", "-d", "proxy_db"
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                print("PostgreSQL已就绪!")
                return True
        except Exception:
            pass
            
        print(f"等待中... ({i+1}/{max_retries})")
        time.sleep(2)
    
    print("PostgreSQL启动超时")
    return False

async def init_database():
    """初始化数据库"""
    print("初始化数据库...")
    try:
        # 运行数据库初始化脚本
        result = subprocess.run([
            sys.executable, "init_db.py"
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"数据库初始化失败: {result.stderr}")
            return False
            
        print("数据库初始化成功!")
        return True
    except Exception as e:
        print(f"初始化数据库时出错: {e}")
        return False

def start_proxy_service():
    """启动代理服务"""
    print("启动代理服务...")
    try:
        # 启动FastAPI服务
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "app.main:app", 
            "--host", "0.0.0.0", 
            "--port", "8000",
            "--reload"
        ])
    except KeyboardInterrupt:
        print("\n代理服务已停止")
    except Exception as e:
        print(f"启动代理服务时出错: {e}")

async def main():
    """主启动流程"""
    print("=== 代理服务启动脚本 ===")
    
    # 检查是否已有PostgreSQL连接
    if await check_postgres_connection():
        print("PostgreSQL已连接，直接启动服务...")
        start_proxy_service()
        return
    
    # 启动PostgreSQL
    if not start_postgres():
        print("启动失败")
        return
    
    # 等待PostgreSQL就绪
    if not wait_for_postgres():
        print("PostgreSQL启动超时，请检查Docker状态")
        return
    
    # 等待额外时间确保完全初始化
    print("等待数据库完全初始化...")
    time.sleep(5)
    
    # 初始化数据库
    if not await init_database():
        print("数据库初始化失败")
        return
    
    # 启动代理服务
    print("\n=== 启动代理服务 ===")
    print("访问地址:")
    print("- 代理服务: http://localhost:8000")
    print("- API文档: http://localhost:8000/docs")
    print("- 数据库管理: http://localhost:8080")
    print("- 按 Ctrl+C 停止服务")
    print("=" * 40)
    
    start_proxy_service()

if __name__ == "__main__":
    asyncio.run(main())
