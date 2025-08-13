# Universal HTTP Proxy Service

一个高性能、功能丰富的通用HTTP代理服务，支持负载均衡、健康检查、缓存等企业级功能。

## 🚀 特性

- **多种负载均衡算法**: 轮询、加权轮询、最少连接、随机选择
- **健康检查**: 自动监测后端服务状态
- **智能缓存**: 可配置的请求缓存机制
- **流式传输**: 支持Server-Sent Events和大文件传输
- **请求重试**: 智能故障重试机制
- **监控统计**: 实时请求统计和性能监控
- **RESTful API**: 完整的配置管理接口
- **Agent API支持**: 专门支持Agent工作流转发
- **高性能**: 基于FastAPI和aiohttp的异步架构

## 📦 安装

```bash
# 克隆项目
git clone https://github.com/your-org/universal-proxy.git
cd universal-proxy

# 安装依赖
pip install -r requirements.txt

# 启动服务
python start.py
# 或者使用uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 🧪 测试

### 运行完整测试套件
```bash
python tests/run_all_tests.py
```

### 运行单个测试
```bash
# 基础功能测试
python tests/test_basic.py

# Agent工作流测试  
python tests/test_agent_workflow.py

# 性能测试
python tests/test_performance.py
```

详细测试说明请参考 [tests/README.md](tests/README.md)

## 🔧 快速开始

### 1. 创建代理配置

```bash
curl -X POST "http://localhost:8000/api/proxy/configs" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-api-proxy",
    "targets": [
      {
        "url": "http://api1.example.com",
        "weight": 2,
        "health_check_url": "http://api1.example.com/health"
      },
      {
        "url": "http://api2.example.com", 
        "weight": 1,
        "health_check_url": "http://api2.example.com/health"
      }
    ],
    "load_balance_strategy": "weighted_round_robin",
    "enable_caching": true,
    "cache_ttl": 300
  }'
```

### 2. 使用代理转发请求

```bash
# GET请求
curl "http://localhost:8000/api/proxy/my-api-proxy/users?page=1"

# POST请求
curl -X POST "http://localhost:8000/api/proxy/my-api-proxy/users" \
  -H "Content-Type: application/json" \
  -d '{"name": "John", "email": "john@example.com"}'
```

### 3. 查看统计信息

```bash
curl "http://localhost:8000/api/proxy/my-api-proxy/stats"
```

## 🐳 Docker 部署

```bash
# 构建镜像
docker build -t universal-proxy .

# 运行容器
docker run -d \
  --name universal-proxy \
  -p 8000:8000 \
  universal-proxy
```
