#!/usr/bin/env python3
"""
Universal Proxy Service 启动脚本
"""

import os
import sys
import uvicorn
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.core.config import settings


def main():
    """启动应用"""
    print("🚀 启动Universal HTTP Proxy Service")
    print(f"📍 监听地址: {settings.HOST}:{settings.PORT}")
    print(f"📋 日志级别: {settings.LOG_LEVEL}")
    print(f"📁 日志文件: {settings.LOG_FILE}")
    
    # 确保日志目录存在
    os.makedirs(os.path.dirname(settings.LOG_FILE), exist_ok=True)
    
    # 启动服务
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True,
        log_level=settings.LOG_LEVEL.lower(),
        access_log=True
    )


if __name__ == "__main__":
    main()
