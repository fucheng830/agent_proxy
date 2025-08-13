# 测试目录

这个目录包含了Universal HTTP Proxy服务的所有测试文件。

## 测试文件结构

```
tests/
├── run_all_tests.py          # 测试套件入口，运行所有测试
├── test_basic.py             # 基础功能测试（健康检查、配置管理等）
├── test_agent_workflow.py    # Agent工作流API测试
├── test_performance.py       # 性能和压力测试
├── test_proxy.py            # 原有的代理功能测试
└── README.md                # 本文件
```

## 如何运行测试

### 运行所有测试
```bash
# 运行完整测试套件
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

## 测试前提

1. **启动代理服务器**
   ```bash
   python start.py
   ```

2. **确保网络连接**
   - 代理服务器运行在 `http://localhost:8000`
   - 目标Agent服务器可访问 (`http://82.156.12.112:6317/`)

## 测试配置

### Agent测试配置
- **Agent ID**: `64d891a9-342f-40eb-8bc2-8ec29d71f84d`
- **API Key**: `app-vuDt4VAYhWKYuyZ9y1tpXqzi`
- **目标服务器**: `http://82.156.12.112:6317/`

### 测试场景
1. **基础功能**: 健康检查、配置管理、错误处理
2. **Agent工作流**: 完整的招聘场景测试（职位匹配）
3. **性能测试**: 并发请求、压力测试、响应时间

## 期望结果

所有测试通过表示：
- ✅ 代理服务正常运行
- ✅ Agent API转发功能正常
- ✅ 认证和授权正常
- ✅ 负载均衡和健康检查正常
- ✅ 性能指标达标

## 故障排除

### 常见问题

1. **连接错误**: 检查代理服务器是否启动
2. **认证失败**: 检查API key配置
3. **超时错误**: 检查网络连接和目标服务器状态
4. **404错误**: 检查路由配置

### 调试方法
```bash
# 查看服务器日志
tail -f logs/proxy.log

# 检查服务器状态
curl http://localhost:8000/health

# 查看配置列表
curl http://localhost:8000/api/configs
```
