-- PostgreSQL初始化脚本
-- 为代理服务创建数据库和用户

-- 创建用户（如果不存在）
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'proxy_user') THEN
        CREATE USER proxy_user WITH PASSWORD 'proxy_pass';
    END IF;
END
$$;

-- 授予数据库权限
GRANT ALL PRIVILEGES ON DATABASE proxy_db TO proxy_user;

-- 连接到proxy_db数据库
\c proxy_db

-- 授予schema权限
GRANT ALL ON SCHEMA public TO proxy_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO proxy_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO proxy_user;

-- 设置默认权限
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO proxy_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO proxy_user;

-- 创建扩展（如果需要）
-- CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 输出成功信息
\echo 'PostgreSQL初始化完成!'
