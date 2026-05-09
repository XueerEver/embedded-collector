.PHONY: help up down restart logs status \
        db-init db-migrate db-seed \
        lint lint-py lint-ts format format-py format-ts test test-py test-ts \
        dev-api dev-collector dev-processor dev-frontend \
        build clean docker-prune

# === 默认目标 ===
help: ## 显示帮助信息
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-25s\033[0m %s\n", $$1, $$2}'

# === 容器管理 ===
up: ## 启动全部中间件（PostgreSQL / Redis / ES / Neo4j / MinIO）
	docker compose -f docker-compose.yml up -d

down: ## 停止并移除全部中间件容器
	docker compose -f docker-compose.yml down

restart: ## 重启全部中间件
	docker compose -f docker-compose.yml restart

logs: ## 查看中间件日志
	docker compose -f docker-compose.yml logs -f

status: ## 查看中间件运行状态
	docker compose -f docker-compose.yml ps

# === 开发服务 ===
dev-api: ## 启动 API 开发服务
	docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d api

dev-collector: ## 启动采集开发服务
	docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d collector

dev-processor: ## 启动数据处理开发服务
	docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d processor

dev-frontend: ## 启动前端开发服务
	docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d frontend

dev-all: ## 启动全部开发服务
	docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d

dev-down: ## 停止全部开发服务
	docker compose -f docker-compose.yml -f docker-compose.dev.yml down

# === 数据库 ===
db-init: ## 初始化数据库 Schema（通过 Alembic）
	docker compose -f docker-compose.yml -f docker-compose.dev.yml run --rm api alembic upgrade head

db-migrate: ## 生成新的数据库迁移脚本
	docker compose -f docker-compose.yml -f docker-compose.dev.yml run --rm api alembic revision --autogenerate -m "auto migration"

db-seed: ## 运行种子数据脚本
	docker compose -f docker-compose.yml -f docker-compose.dev.yml run --rm api python data/seed.py

# === 代码质量 ===
lint: lint-py lint-ts ## 运行全部代码检查

lint-py: ## Python 代码检查（Black/isort/mypy/pylint）
	black --check --line-length 100 services/
	isort --check-only --profile black --line-length 100 services/
	mypy --ignore-missing-imports services/
	pylint --disable=C0114,C0115,C0116 --max-line-length=100 services/

lint-ts: ## TypeScript 代码检查（Prettier/ESLint）
	cd frontend && npx prettier --check "src/**/*.{ts,tsx}"
	cd frontend && npx eslint "src/**/*.{ts,tsx}"

format: format-py format-ts ## 运行全部代码格式化

format-py: ## Python 代码格式化（Black + isort）
	black --line-length 100 services/
	isort --profile black --line-length 100 services/

format-ts: ## TypeScript 代码格式化（Prettier）
	cd frontend && npx prettier --write "src/**/*.{ts,tsx}"

# === 测试 ===
test: test-py test-ts ## 运行全部测试

test-py: ## Python 单元测试
	cd services && python -m pytest -v --cov=. --cov-report=term-missing

test-ts: ## TypeScript 单元测试
	cd frontend && npx vitest --run --coverage

# === 构建 ===
build: ## 构建全部 Docker 镜像
	docker compose -f docker-compose.yml build
	docker compose -f docker-compose.dev.yml build

clean: ## 清理临时文件
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "node_modules" -exec rm -rf {} + 2>/dev/null || true

docker-prune: ## 清理未使用的 Docker 资源
	docker system prune -f
