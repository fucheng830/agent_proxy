# PostgreSQL代理服务 - 完整启动指南

## 快速启动

### 方法1: 自动启动脚本（推荐）
```bash
# Windows
start_postgres.bat

# Linux/Mac
python startup.py
```

### 方法2: 手动启动
```bash
# 1. 启动PostgreSQL
docker-compose -f docker-compose.postgres.yml up -d

# 2. 等待数据库启动完成（约30秒）

# 3. 初始化数据库
python init_db.py

# 4. 启动代理服务
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## 访问地址
- 代理服务: http://localhost:8000
- API文档: http://localhost:8000/docs
- 数据库管理: http://localhost:8080 (Adminer)
  - 系统: PostgreSQL
  - 服务器: postgres
  - 用户名: proxy_user
  - 密码: proxy_pass
  - 数据库: proxy_db

## 功能特性

### 1. 代理配置管理
```bash
# 创建代理配置
POST /api/agents
{
    "name": "test-agent",
    "target_url": "https://api.example.com",
    "custom_headers": {"Authorization": "Bearer token"},
    "custom_config": {"timeout": 30}
}

# 获取所有配置
GET /api/agents

# 更新配置
PUT /api/agents/test-agent

# 删除配置
DELETE /api/agents/test-agent
```

### 2. 代理转发
```bash
# 转发请求到配置的目标服务
GET /proxy/test-agent/some/path
POST /proxy/test-agent/api/data
```

### 3. 健康检查
```bash
# 检查代理健康状态
GET /api/agents/test-agent/health

# 触发健康检查
POST /api/agents/test-agent/health/check
```

### 4. 统计信息
```bash
# 获取代理统计
GET /api/agents/test-agent/stats

# 获取请求日志
GET /api/agents/test-agent/logs
```

## 数据库结构

### agent_configs表
- id: 主键
- name: 代理名称（唯一）
- target_url: 目标URL
- custom_headers: 自定义请求头（JSON）
- custom_config: 自定义配置（JSON）
- health_check_url: 健康检查URL
- is_active: 是否启用
- last_health_check: 最后健康检查时间
- health_status: 健康状态
- created_at/updated_at: 时间戳

### proxy_logs表
- id: 主键
- agent_name: 关联的代理名称
- method: HTTP方法
- path: 请求路径
- status_code: 响应状态码
- response_time: 响应时间（毫秒）
- error_message: 错误信息
- created_at: 请求时间

## 配置说明

### 数据库连接
环境变量配置：
```bash
DATABASE_URL=postgresql://proxy_user:proxy_pass@localhost:5432/proxy_db
```

### 应用配置
```python
# app/core/config.py
DATABASE_URL = "postgresql://proxy_user:proxy_pass@localhost:5432/proxy_db"
CACHE_TTL = 300  # 配置缓存时间（秒）
```

## 开发调试

### 查看日志
```bash
# 代理服务日志
tail -f logs/proxy.log

# PostgreSQL日志
docker logs proxy_postgres

# 容器状态
docker-compose -f docker-compose.postgres.yml ps
```

### 数据库操作
```bash
# 连接数据库
docker exec -it proxy_postgres psql -U proxy_user -d proxy_db

# 查看表结构
\dt
\d agent_configs
\d proxy_logs

# 查询数据
SELECT * FROM agent_configs;
SELECT * FROM proxy_logs ORDER BY created_at DESC LIMIT 10;
```

### 重置数据库
```bash
# 停止并删除容器
docker-compose -f docker-compose.postgres.yml down -v

# 重新启动
docker-compose -f docker-compose.postgres.yml up -d

# 重新初始化
python init_db.py
```

## 测试

### 集成测试
```bash
# 运行完整测试
python test_postgresql_integration.py

# 单元测试
pytest tests/
```

### 手动测试
```bash
# 1. 创建测试配置
curl -X POST "http://localhost:8000/api/agents" \
     -H "Content-Type: application/json" \
     -d '{"name": "test", "target_url": "https://httpbin.org"}'

# 2. 测试代理转发
curl "http://localhost:8000/proxy/test/get"

# 3. 查看统计
curl "http://localhost:8000/api/agents/test/stats"
```

## 故障排除

### 常见问题

1. **Docker启动失败**
   - 检查Docker Desktop是否运行
   - 检查端口5432是否被占用

2. **数据库连接失败**
   - 等待更长时间让PostgreSQL完全启动
   - 检查数据库用户权限

3. **代理请求失败**
   - 检查目标URL是否可访问
   - 查看proxy.log日志文件

4. **依赖安装问题**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt --force-reinstall
   ```

## 生产部署

### 环境变量
```bash
export DATABASE_URL="postgresql://user:pass@localhost:5432/proxy_db"
export APP_ENV="production"
export LOG_LEVEL="INFO"
```

### 性能优化
- 数据库连接池配置
- 请求缓存机制
- 异步请求处理
- 健康检查策略

### 监控
- 代理请求统计
- 数据库性能监控
- 错误日志分析
- 健康状态监控
