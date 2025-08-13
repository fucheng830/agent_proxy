# Universal HTTP Proxy Service API 文档

## 概述

Universal HTTP Proxy Service 是一个高性能的通用HTTP代理服务，支持负载均衡、健康检查、缓存等企业级功能。

## 基础信息

- **基础URL**: `http://localhost:8000/api`
- **认证**: 无需认证（可扩展）
- **响应格式**: JSON

## API 端点

### 1. 代理配置管理

#### 创建代理配置
```http
POST /proxy/configs
Content-Type: application/json

{
  "name": "my-api-proxy",
  "targets": [
    {
      "url": "http://api1.example.com",
      "weight": 2,
      "max_connections": 100,
      "health_check_url": "http://api1.example.com/health"
    },
    {
      "url": "http://api2.example.com",
      "weight": 1,
      "max_connections": 80,
      "health_check_url": "http://api2.example.com/health"
    }
  ],
  "load_balance_strategy": "weighted_round_robin",
  "enable_caching": true,
  "cache_ttl": 300,
  "health_check_interval": 30,
  "max_retries": 3,
  "timeout": 30
}
```

**响应**:
```json
{
  "name": "my-api-proxy",
  "targets": [...],
  "load_balance_strategy": "weighted_round_robin",
  "enable_caching": true,
  "cache_ttl": 300,
  "health_check_interval": 30,
  "max_retries": 3,
  "timeout": 30,
  "created_at": "2025-08-13T15:00:00Z",
  "updated_at": "2025-08-13T15:00:00Z"
}
```

#### 获取所有代理配置
```http
GET /proxy/configs
```

#### 获取特定代理配置
```http
GET /proxy/configs/{config_name}
```

#### 更新代理配置
```http
PUT /proxy/configs/{config_name}
Content-Type: application/json

{
  "targets": [...],
  "enable_caching": false
}
```

#### 删除代理配置
```http
DELETE /proxy/configs/{config_name}
```

### 2. 请求转发

#### 通用请求转发
```http
{METHOD} /proxy/{config_name}/{path}
```

支持的HTTP方法：
- GET
- POST
- PUT
- DELETE
- PATCH
- HEAD
- OPTIONS

**示例**:
```http
GET /proxy/my-api-proxy/users?page=1
POST /proxy/my-api-proxy/users
PUT /proxy/my-api-proxy/users/123
DELETE /proxy/my-api-proxy/users/123
```

#### 流式请求转发
```http
GET /proxy/{config_name}/stream/{path}
POST /proxy/{config_name}/stream/{path}
```

用于Server-Sent Events或长连接数据流。

### 3. 监控和统计

#### 获取代理统计
```http
GET /proxy/{config_name}/stats
```

**响应**:
```json
{
  "config_name": "my-api-proxy",
  "total_requests": 1000,
  "successful_requests": 950,
  "failed_requests": 50,
  "cached_requests": 200,
  "average_response_time": 0.125,
  "targets_status": [
    {
      "url": "http://api1.example.com",
      "status": "healthy",
      "active_connections": 5,
      "total_requests": 600,
      "failed_requests": 20,
      "average_response_time": 0.110
    }
  ],
  "uptime_seconds": 3600
}
```

#### 手动触发健康检查
```http
POST /proxy/{config_name}/health-check
```

### 4. 服务端点

#### 服务健康检查
```http
GET /health
```

#### 服务根信息
```http
GET /
```

#### 监控指标
```http
GET /metrics
```

## 配置参数说明

### 代理配置 (ProxyConfig)

| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| `name` | string | ✅ | - | 配置名称，唯一标识 |
| `targets` | array | ✅ | - | 目标服务器列表 |
| `load_balance_strategy` | string | ❌ | `round_robin` | 负载均衡策略 |
| `enable_caching` | boolean | ❌ | `false` | 启用缓存 |
| `cache_ttl` | integer | ❌ | `300` | 缓存TTL(秒) |
| `health_check_interval` | integer | ❌ | `30` | 健康检查间隔(秒) |
| `max_retries` | integer | ❌ | `3` | 最大重试次数 |
| `timeout` | integer | ❌ | `30` | 请求超时(秒) |

### 目标服务器 (ProxyTarget)

| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| `url` | string | ✅ | - | 目标服务器URL |
| `weight` | integer | ❌ | `1` | 权重(1-100) |
| `max_connections` | integer | ❌ | `100` | 最大连接数 |
| `health_check_url` | string | ❌ | `null` | 健康检查URL |

### 负载均衡策略

| 策略 | 说明 |
|------|------|
| `round_robin` | 轮询 |
| `weighted_round_robin` | 加权轮询 |
| `least_connections` | 最少连接 |
| `random` | 随机选择 |

## 响应头

### 缓存相关
- `X-Cache`: `HIT` 或 `MISS` - 表示请求是否命中缓存

### 错误处理

所有错误响应都遵循以下格式：
```json
{
  "error": "错误类型",
  "detail": "详细错误信息"
}
```

常见错误码：
- `400`: 请求参数错误
- `404`: 配置或资源不存在
- `409`: 配置名称冲突
- `500`: 服务内部错误
- `502`: 请求转发失败
- `503`: 所有目标服务器不可用

## 使用示例

### 1. 基本用法

```bash
# 1. 创建代理配置
curl -X POST "http://localhost:8000/api/proxy/configs" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "httpbin-proxy",
    "targets": [{"url": "http://httpbin.org", "weight": 1}],
    "enable_caching": true
  }'

# 2. 使用代理
curl "http://localhost:8000/api/proxy/httpbin-proxy/get?test=1"

# 3. 查看统计
curl "http://localhost:8000/api/proxy/httpbin-proxy/stats"
```

### 2. 高级配置

```bash
# 多目标负载均衡
curl -X POST "http://localhost:8000/api/proxy/configs" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "api-cluster",
    "targets": [
      {
        "url": "http://api1.internal:8080",
        "weight": 3,
        "health_check_url": "http://api1.internal:8080/health"
      },
      {
        "url": "http://api2.internal:8080", 
        "weight": 2,
        "health_check_url": "http://api2.internal:8080/health"
      }
    ],
    "load_balance_strategy": "weighted_round_robin",
    "enable_caching": true,
    "cache_ttl": 600,
    "max_retries": 5,
    "timeout": 30
  }'
```

### 3. 流式请求

```bash
# Server-Sent Events
curl "http://localhost:8000/api/proxy/my-proxy/stream/events"

# 长连接数据流
curl "http://localhost:8000/api/proxy/my-proxy/stream/data"
```

## 监控集成

### Prometheus 指标

访问 `/metrics` 端点获取 Prometheus 格式的监控指标：

```
proxy_configs_total 5
proxy_requests_total 10000
service_uptime_seconds 3600
```

### 日志格式

服务使用结构化日志，格式如下：
```
2025-08-13 15:00:00 | INFO | proxy_service:forward_request:123 - 请求转发成功: GET /api/users -> http://api1.example.com/api/users (200, 0.125s)
```

## 性能调优

### 连接池配置

通过环境变量调整连接池：
```env
MAX_CONNECTIONS=100
MAX_CONNECTIONS_PER_HOST=30
CONNECTION_TIMEOUT=10
```

### 缓存配置

```env
CACHE_SIZE=1000
CACHE_CLEANUP_INTERVAL=60
DEFAULT_CACHE_TTL=300
```

### 健康检查

```env
DEFAULT_HEALTH_CHECK_INTERVAL=30
```

## 部署建议

### Docker 部署

```bash
docker build -t universal-proxy .
docker run -d -p 8000:8000 universal-proxy
```

### 生产环境

1. 使用反向代理 (Nginx/Traefik)
2. 配置SSL/TLS终止
3. 设置适当的资源限制
4. 启用监控和日志收集
5. 配置健康检查和自动重启
