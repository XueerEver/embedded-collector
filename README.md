# 嵌入式厂商信息采集与分析平台

构建一个集信息聚合、智能分析、学习辅助于一体的综合性平台，成为嵌入式工程师的智能情报助手与研发工具箱。

## 快速开始

### 前置要求

- Docker Desktop / OrbStack
- VS Code + Dev Containers 插件

### 1. 启动中间件

```bash
cp .env.example .env
make up
```

启动后访问：

| 服务 | 地址 |
|------|------|
| PostgreSQL | `localhost:5432` |
| Redis | `localhost:6379` |
| Elasticsearch | `http://localhost:9200` |
| Neo4j | `http://localhost:7474` |
| MinIO Console | `http://localhost:9001` |

### 2. 启动开发服务

```bash
make dev-all
```

| 服务 | 地址 |
|------|------|
| 前端 | `http://localhost:5173` |
| API 文档 (Swagger) | `http://localhost:8000/api/v1/docs` |

### 3. 使用 Dev Container（推荐）

用 VS Code 打开项目，点击"Reopen in Container"，所有依赖将自动配置。

## 常用命令

| 命令 | 说明 |
|------|------|
| `make up` | 启动全部中间件 |
| `make down` | 停止全部中间件 |
| `make dev-all` | 启动全部开发服务 |
| `make lint` | 代码检查 |
| `make format` | 代码格式化 |
| `make test` | 运行测试 |
| `make db-init` | 初始化数据库 |
| `make help` | 查看全部命令 |

## 项目结构

```
embedded-collector/
├── .devcontainer/          # 开发容器配置
├── .github/workflows/      # CI/CD
├── services/               # 后端微服务
│   ├── api/                # 内容与用户 API (FastAPI)
│   ├── collector/          # 采集调度服务 (Scrapy)
│   ├── processor/          # 数据处理与 AI 分析 (Celery)
│   ├── gateway/            # API 网关配置 (Nginx)
│   └── notification/       # 通知推送服务
├── frontend/               # 前端 (React + TypeScript)
├── data/                   # 数据库初始化脚本
├── docs/                   # 设计文档
├── docker-compose.yml      # 中间件编排
├── docker-compose.dev.yml  # 开发服务编排
└── Makefile                # 命令快捷方式
```

## 文档

详细设计文档见 [docs/](./docs/) 目录：

- [开发路线图](./docs/01-开发路线图.md)
- [系统架构设计](./docs/02-系统架构设计.md)
- [数据模型设计](./docs/03-数据模型与存储设计.md)
- [API 接口设计](./docs/04-API接口设计.md)
- [采集与数据处理设计](./docs/05-采集与数据处理设计.md)
- [前端设计](./docs/06-前端设计.md)
