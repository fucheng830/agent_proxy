@echo off
echo Starting Universal HTTP Proxy Service...

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    pause
    exit /b 1
)

REM 检查依赖是否安装
python -c "import fastapi, uvicorn, aiohttp" >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
)

REM 创建日志目录
if not exist "logs" mkdir logs

REM 启动服务
echo Starting proxy service on http://localhost:8000
python start.py

pause
