# Universal HTTP Proxy Service

基于PostgreSQL的企业级Agent代理服务，提供完整的Agent配置管理、请求转发和监控功能。

## 🎯 项目概述

Universal HTTP Proxy Service 是一个高性能的Agent代理服务，专门为AI Agent API提供智能路由、配置管理和监控功能。该服务已完成从内存存储到PostgreSQL数据库的完整升级，现在支持企业级的持久化配置管理。

## ✨ 核心特性

### 🗄️ PostgreSQL数据库驱动
- 使用SQLAlchemy 2.0 + asyncpg异步驱动
- 完整的数据库模型定义（agent_configs、proxy_logs表）
- 自动表创建和数据库初始化
- 连接池管理和事务处理

### 🔧 Agent配置管理
- 数据库驱动的Agent配置存储
- 完整的CRUD API（创建、读取、更新、删除）
- Agent健康检查和状态监控
- 配置缓存机制（TTL支持）

### 📊 请求监控系统
- 所有代理请求的详细日志记录
- 性能指标收集（响应时间、状态码等）
- 日志查询和统计API
- 错误追踪和重试计数

### 🌐 RESTful API
- Agent配置管理API
- 健康检查API
- 统计信息API
- 日志查询API
- 完整的Swagger/OpenAPI文档

## 📋 系统要求

- Python 3.8+
- PostgreSQL 12+
- 内存：512MB+
- 磁盘：100MB+

## 🛠️ 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

## 🚀 快速开始

### 1. 环境配置

创建 `.env` 文件：

```env
# PostgreSQL数据库配置
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/hr_recruitment
POSTGRES_SERVER=localhost
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password
POSTGRES_DB=hr_recruitment
POSTGRES_PORT=5432

# 应用配置
APP_NAME=Universal Proxy
APP_VERSION=1.0.0
DEBUG=true
LOG_LEVEL=INFO

# 代理配置
DEFAULT_TIMEOUT=30
MAX_RETRIES=3
CACHE_TTL=300
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 初始化数据库

```bash
# 测试数据库连接
python test_hr_connection.py

# 初始化数据库表结构
python init_hr_db.py
```

### 4. 启动服务

```bash
# 方法1: 自动启动（推荐）
python startup.py

# 方法2: 手动启动
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## 🌐 API接口

服务启动后，可以访问：

- **API文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health
- **Agent配置**: http://localhost:8000/agent-configs
- **统计信息**: http://localhost:8000/statistics
- **日志查询**: http://localhost:8000/logs

启动服务后访问：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🎯 使用方法

### 1. 创建Agent配置

```bash
curl -X POST "http://localhost:8000/api/agents" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "my-agent-001",
    "name": "我的Agent",
    "description": "用于工作流处理的Agent",
    "api_key": "your-api-key",
    "base_url": "https://your-api-server.com/",
    "timeout": 30,
    "health_check_enabled": true
  }'
```

### 2. 发送Agent API请求

```bash
curl -X POST "http://localhost:8000/api/my-agent-001/v1/workflows/run" \
  -H "Content-Type: application/json" \
  -d '{
    "workflow_id": "workflow-123",
    "inputs": {
      "resume": "软件工程师简历内容...",
      "job": "Python开发工程师职位描述..."
    }
  }'
```

### 3. 查看Agent配置

```bash
curl "http://localhost:8000/api/agents/my-agent-001"
```

### 4. 获取统计信息

```bash
curl "http://localhost:8000/api/agents/my-agent-001/stats"
```

### 5. 查看请求日志

```bash
curl "http://localhost:8000/api/agents/my-agent-001/logs"
```

## 🏗️ 架构说明

### 核心组件

1. **FastAPI应用** (`app/main.py`)
   - HTTP服务器和路由管理
   - 中间件和生命周期管理

2. **Agent配置管理** (`app/api/agent_config.py`)
   - Agent配置的CRUD操作
   - 健康检查和统计信息

3. **Agent代理服务** (`app/services/agent_proxy_service.py`)
   - 核心代理转发逻辑
   - 请求缓存和头部处理

4. **数据库模型** (`app/models/database.py`)
   - AgentConfig: Agent配置存储
   - ProxyLog: 代理请求日志

5. **数据访问层** (`app/services/agent_repository.py`)
   - 数据库操作封装
   - 查询和统计功能

### 数据库设计

#### agent_configs 表
```sql
CREATE TABLE agent_configs (
    id SERIAL PRIMARY KEY,
    agent_id VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(200),
    description TEXT,
    api_key VARCHAR(500) NOT NULL,
    base_url VARCHAR(500) NOT NULL,
    timeout INTEGER DEFAULT 30,
    max_retries INTEGER DEFAULT 3,
    cache_ttl INTEGER DEFAULT 300,
    weight INTEGER DEFAULT 1,
    max_connections INTEGER DEFAULT 100,
    health_check_enabled BOOLEAN DEFAULT true,
    health_check_url VARCHAR(500),
    health_check_interval INTEGER DEFAULT 30,
    custom_headers TEXT,
    custom_config TEXT,
    is_active BOOLEAN DEFAULT true,
    is_healthy BOOLEAN DEFAULT true,
    last_health_check TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    created_by VARCHAR(100),
    updated_by VARCHAR(100)
);
```

#### proxy_logs 表
```sql
CREATE TABLE proxy_logs (
    id SERIAL PRIMARY KEY,
    agent_id VARCHAR(100),
    request_method VARCHAR(10) NOT NULL,
    request_path VARCHAR(1000) NOT NULL,
    request_headers TEXT,
    request_body_size INTEGER DEFAULT 0,
    response_status INTEGER NOT NULL,
    response_headers TEXT,
    response_body_size INTEGER DEFAULT 0,
    duration_ms REAL NOT NULL,
    target_url VARCHAR(1000) NOT NULL,
    error_message TEXT,
    retry_count INTEGER DEFAULT 0,
    timestamp TIMESTAMP DEFAULT NOW()
);
```

## 🧪 测试

### 运行所有测试

```bash
python tests/run_all_tests.py
```

### 运行特定测试

```bash
# 基础功能测试
python -m pytest tests/test_basic.py -v

# 数据库测试
python -m pytest tests/test_database.py -v

# Agent工作流测试
python -m pytest tests/test_agent_workflow.py -v

# 性能测试
python -m pytest tests/test_performance.py -v
```

## 📊 监控和日志

### 健康检查端点

- **全局健康检查**: `GET /health`
- **Agent健康检查**: `POST /api/agents/{agent_id}/health-check`

### 日志配置

日志文件位置：`logs/proxy.log`

日志级别可通过环境变量 `LOG_LEVEL` 设置：
- DEBUG: 详细调试信息
- INFO: 一般信息（默认）
- WARNING: 警告信息
- ERROR: 错误信息

### 统计信息

每个Agent的统计信息包括：
- 总请求数
- 成功请求数
- 失败请求数
- 成功率
- 平均响应时间

## 🔧 配置选项

### 环境变量

| 变量名 | 描述 | 默认值 |
|--------|------|--------|
| `DATABASE_URL` | PostgreSQL连接URL | 必须设置 |
| `HOST` | 服务监听地址 | 0.0.0.0 |
| `PORT` | 服务端口 | 8000 |
| `LOG_LEVEL` | 日志级别 | INFO |
| `DEFAULT_TIMEOUT` | 默认请求超时(秒) | 30 |
| `MAX_CONNECTIONS` | 最大连接数 | 100 |
| `CACHE_SIZE` | 缓存大小限制 | 1000 |

### Agent配置选项

每个Agent配置支持以下选项：

- **基础配置**
  - `agent_id`: 唯一标识符
  - `name`: 显示名称
  - `description`: 描述信息

- **连接配置**
  - `api_key`: API密钥
  - `base_url`: 目标服务器URL
  - `timeout`: 请求超时时间
  - `max_retries`: 最大重试次数

- **缓存配置**
  - `cache_ttl`: 缓存生存时间

- **负载均衡配置**
  - `weight`: 权重
  - `max_connections`: 最大连接数

- **健康检查配置**
  - `health_check_enabled`: 是否启用
  - `health_check_url`: 检查URL
  - `health_check_interval`: 检查间隔

- **自定义配置**
  - `custom_headers`: 自定义请求头
  - `custom_config`: 自定义配置

## 🚀 部署

### 生产环境部署

1. **使用Docker**

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

2. **使用systemd服务**

创建 `/etc/systemd/system/proxy-service.service`:

```ini
[Unit]
Description=Universal Proxy Service
After=network.target postgresql.service

[Service]
Type=exec
User=proxy
WorkingDirectory=/opt/proxy-service
Environment=PATH=/opt/proxy-service/venv/bin
ExecStart=/opt/proxy-service/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

### 性能调优

1. **数据库优化**
   - 配置适当的连接池大小
   - 定期清理日志表
   - 设置合适的索引

2. **应用优化**
   - 调整缓存大小和TTL
   - 配置合适的超时时间
   - 监控内存使用情况

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License

## 📞 支持

如需帮助，请：
1. 查看文档和FAQ
2. 提交Issue
3. 联系维护团队
