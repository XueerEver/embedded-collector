-- 嵌入式厂商信息采集与分析平台 - PostgreSQL 初始化脚本
-- 创建数据库扩展和基础 Schema

-- 启用 UUID 生成扩展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- 创建 Schema（按模块划分）
CREATE SCHEMA IF NOT EXISTS content;
CREATE SCHEMA IF NOT EXISTS collection;
CREATE SCHEMA IF NOT EXISTS auth;

-- 设置默认搜索路径
ALTER DATABASE embedded_collector SET search_path TO content, collection, auth, public;
