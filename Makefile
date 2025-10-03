.PHONY: help install dev test lint format clean run docker-build docker-up docker-down

# 默认目标
.DEFAULT_GOAL := help

# 显示帮助信息
help:
	@echo "AI Gateway - 可用命令:"
	@echo ""
	@echo "  make install      - 安装项目依赖"
	@echo "  make install-dev  - 安装开发依赖"
	@echo "  make dev          - 启动开发服务器 (auto-reload)"
	@echo "  make run          - 启动生产服务器"
	@echo "  make test         - 运行测试"
	@echo "  make test-cov     - 运行测试并生成覆盖率报告"
	@echo "  make lint         - 运行代码检查 (ruff + mypy)"
	@echo "  make format       - 格式化代码 (black + isort)"
	@echo "  make format-check - 检查代码格式"
	@echo "  make clean        - 清理临时文件"
	@echo "  make docker-build - 构建 Docker 镜像"
	@echo "  make docker-up    - 启动 Docker Compose 服务"
	@echo "  make docker-down  - 停止 Docker Compose 服务"
	@echo ""

# 安装依赖
install:
	poetry install --no-dev

# 安装开发依赖
install-dev:
	poetry install

# 启动开发服务器
dev:
	poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8808

# 启动生产服务器
run:
	poetry run gunicorn app.main:app \
		--worker-class uvicorn.workers.UvicornWorker \
		--workers 4 \
		--bind 0.0.0.0:8808

# 运行测试
test:
	poetry run pytest -v

# 运行测试并生成覆盖率
test-cov:
	poetry run pytest --cov=app --cov-report=html --cov-report=term-missing

# 代码检查
lint:
	poetry run ruff check app/ tests/
	poetry run mypy app/

# 格式化代码
format:
	poetry run black app/ tests/
	poetry run isort app/ tests/

# 检查代码格式
format-check:
	poetry run black --check app/ tests/
	poetry run isort --check app/ tests/

# 运行所有质量检查
quality: format lint test

# 清理临时文件
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf dist/ build/ htmlcov/ .coverage

# Docker 相关命令
docker-build:
	docker build -t ai-gateway:latest .

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f app

docker-restart:
	docker-compose restart app

# 监控服务启动
monitoring-up:
	docker-compose --profile monitoring up -d

monitoring-down:
	docker-compose --profile monitoring down
