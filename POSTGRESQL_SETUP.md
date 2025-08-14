# PostgreSQL数据库设置指南

## 1. 安装PostgreSQL

### Windows (推荐使用PostgreSQL官方安装包)
1. 下载PostgreSQL: https://www.postgresql.org/download/windows/
2. 安装时记住设置的超级用户密码
3. 默认端口为5432

### 使用Docker (推荐)
```bash
# 拉取PostgreSQL镜像
docker pull postgres:15

# 运行PostgreSQL容器
docker run -d \
  --name postgres-proxy \
  -e POSTGRES_DB=proxy_db \
  -e POSTGRES_USER=proxy_user \
  -e POSTGRES_PASSWORD=proxy_pass \
  -p 5432:5432 \
  postgres:15
```

## 2. 创建数据库和用户

连接到PostgreSQL并执行以下命令：

```sql
-- 创建用户
CREATE USER proxy_user WITH PASSWORD 'proxy_pass';

-- 创建数据库
CREATE DATABASE proxy_db OWNER proxy_user;

-- 授予权限
GRANT ALL PRIVILEGES ON DATABASE proxy_db TO proxy_user;

-- 连接到proxy_db数据库
\c proxy_db

-- 授予schema权限
GRANT ALL ON SCHEMA public TO proxy_user;
```

## 3. 配置环境变量

创建`.env`文件并配置数据库连接：

```bash
DATABASE_URL=postgresql+asyncpg://proxy_user:proxy_pass@localhost:5432/proxy_db
```

## 4. 初始化数据库

运行数据库初始化脚本：

```bash
python init_db.py
```

## 5. 验证连接

启动应用并检查日志：

```bash
python start.py
```

应该看到类似以下的日志：
```
🔧 初始化数据库...
✅ 数据库初始化成功
```

## 6. 数据库表结构

### agent_configs 表
存储Agent配置信息，包括：
- agent_id: Agent唯一标识
- name: 配置名称
- api_key: API密钥
- base_url: 目标服务器URL
- 各种代理和健康检查配置
- 自定义头部和配置

### proxy_logs 表
存储代理请求日志，包括：
- 请求和响应信息
- 性能指标
- 错误信息
- 时间戳

## 7. 故障排除

### 连接失败
1. 检查PostgreSQL服务是否运行
2. 确认端口5432是否开放
3. 验证用户名和密码
4. 检查防火墙设置

### 权限错误
```sql
-- 重新授予权限
GRANT ALL PRIVILEGES ON DATABASE proxy_db TO proxy_user;
GRANT ALL ON SCHEMA public TO proxy_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO proxy_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO proxy_user;
```

### 查看数据库状态
```sql
-- 查看数据库列表
\l

-- 查看表列表
\dt

-- 查看Agent配置
SELECT * FROM agent_configs;

-- 查看代理日志
SELECT * FROM proxy_logs ORDER BY timestamp DESC LIMIT 10;
```

## 8. 生产环境配置

### 安全设置
1. 使用强密码
2. 限制网络访问
3. 启用SSL连接
4. 定期备份数据

### 性能优化
1. 调整连接池大小
2. 配置适当的超时时间
3. 监控数据库性能
4. 定期清理日志表

### SSL连接示例
```bash
DATABASE_URL=postgresql+asyncpg://proxy_user:proxy_pass@localhost:5432/proxy_db?ssl=require
```
