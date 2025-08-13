# Agent Workflow API 代理实现

## 概述

本项目已成功实现了Agent Workflow API的代理转发功能，将请求从：
```
/api/{agent_id}/v1/workflows/run
```
转发到目标服务器：
```
http://82.156.12.112:6317/v1/workflows/run
```

并自动添加认证头：
```
Authorization: Bearer 64d891a9-342f-40eb-8bc2-8ec29d71f84d
```

## 配置信息

### Agent配置
- **Agent ID**: `app-vuDt4VAYhWKYuyZ9y1tpXqzi`
- **API Key**: `64d891a9-342f-40eb-8bc2-8ec29d71f84d`
- **目标服务器**: `http://82.156.12.112:6317/`

### 代理服务配置
- **监听地址**: `http://localhost:8000`
- **健康检查**: `http://localhost:8000/health`
- **API文档**: `http://localhost:8000/docs`

## 使用方法

### 1. 启动代理服务

```bash
cd d:\workspace\Agent\interview_aI\universal_proxy
python -m app.main
```

服务启动后会在 `http://localhost:8000` 监听请求。

### 2. 发送Agent工作流请求

#### 使用curl:
```bash
curl -X POST \
  http://localhost:8000/api/app-vuDt4VAYhWKYuyZ9y1tpXqzi/v1/workflows/run \
  -H "Content-Type: application/json" \
  -d '{
    "inputs": {
      "query": "What is the weather like today?"
    },
    "response_mode": "blocking",
    "user": "test_user"
  }'
```

#### 使用Python requests:
```python
import requests

url = "http://localhost:8000/api/app-vuDt4VAYhWKYuyZ9y1tpXqzi/v1/workflows/run"
payload = {
    "inputs": {
        "query": "Hello, how are you?"
    },
    "response_mode": "blocking",
    "user": "test_user"
}

response = requests.post(url, json=payload)
print(f"状态码: {response.status_code}")
print(f"响应: {response.json()}")
```

#### 使用JavaScript fetch:
```javascript
const url = "http://localhost:8000/api/app-vuDt4VAYhWKYuyZ9y1tpXqzi/v1/workflows/run";
const payload = {
    inputs: {
        query: "Hello, how are you?"
    },
    response_mode: "blocking",
    user: "test_user"
};

fetch(url, {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json'
    },
    body: JSON.stringify(payload)
})
.then(response => response.json())
.then(data => console.log(data));
```

## 实现特性

### 1. 自动路径转换
- 输入路径: `/api/app-vuDt4VAYhWKYuyZ9y1tpXqzi/v1/workflows/run`
- 目标路径: `/v1/workflows/run`

### 2. 自动认证
代理服务会自动添加以下认证头：
```
Authorization: Bearer 64d891a9-342f-40eb-8bc2-8ec29d71f84d
```

### 3. 支持的HTTP方法
- GET
- POST  
- PUT
- PATCH
- DELETE

### 4. 请求头处理
- 自动移除不需要转发的头部（host, content-length等）
- 保留原始请求的其他头部
- 添加必要的认证头部

### 5. 错误处理
- 404: Agent配置未找到
- 502: 请求转发失败
- 503: 目标服务不可用
- 500: 内部服务错误

## 配置扩展

### 添加新的Agent配置

可以通过以下方式添加新的Agent：

#### 1. 修改配置文件
在 `app/core/config.py` 中的 `AGENT_CONFIGS` 字典中添加新配置：

```python
AGENT_CONFIGS: Dict[str, Dict[str, str]] = Field(
    default={
        "app-vuDt4VAYhWKYuyZ9y1tpXqzi": {
            "api_key": "64d891a9-342f-40eb-8bc2-8ec29d71f84d",
            "base_url": "http://82.156.12.112:6317/"
        },
        "new-agent-id": {
            "api_key": "your-api-key",
            "base_url": "http://your-server/"
        }
    },
    description="预定义的Agent配置"
)
```

#### 2. 使用环境变量
设置环境变量：
```bash
set AGENT_NEW_AGENT_ID_API_KEY=your-api-key
set AGENT_NEW_AGENT_ID_BASE_URL=http://your-server/
```

## 监控和日志

### 健康检查
```bash
curl http://localhost:8000/health
```

### 查看日志
日志文件位置: `logs/proxy.log`

### API文档
访问 `http://localhost:8000/docs` 查看完整的API文档。

## 测试

运行测试脚本验证功能：
```bash
python simple_test_agent.py
```

## 文件结构

```
universal_proxy/
├── app/
│   ├── api/
│   │   └── proxy.py          # API路由，包含Agent转发逻辑
│   ├── core/
│   │   └── config.py         # 配置管理，包含Agent配置
│   ├── models/
│   │   └── proxy.py          # 数据模型
│   ├── services/
│   │   └── proxy_service.py  # 代理服务核心逻辑
│   └── main.py              # 主应用入口
├── simple_test_agent.py     # 测试脚本
└── README.md               # 说明文档
```

## 注意事项

1. **端口冲突**: 确保8000端口未被其他服务占用
2. **网络连接**: 确保能够访问目标服务器 `http://82.156.12.112:6317`
3. **认证信息**: API密钥需要保密，生产环境建议使用环境变量
4. **日志监控**: 定期检查日志文件以发现潜在问题
5. **性能优化**: 根据实际负载调整连接池和超时设置

## 故障排除

### 1. 服务无法启动
- 检查端口是否被占用
- 确认Python环境和依赖包正确安装

### 2. 代理转发失败
- 检查目标服务器是否可访问
- 验证API密钥是否正确
- 查看日志文件获取详细错误信息

### 3. 认证失败
- 确认Agent ID和API密钥匹配
- 检查Authorization头部是否正确添加

通过以上配置，您的Agent Workflow API代理服务已经成功实现并可以投入使用！
