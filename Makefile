.PHONY: help install format lint test run migrate revision upgrade downgrade clean docker-build docker-up docker-down

help:
	@echo "Debate Arena - Makefile Commands"
	@echo "================================="
	@echo "install       - Install Python dependencies"
	@echo "format        - Format code with black and isort"
	@echo "lint          - Run code linters (flake8, ruff)"
	@echo "test          - Run tests with pytest"
	@echo "run           - Run development server with uvicorn"
	@echo "migrate       - Run Alembic migrations (upgrade head)"
	@echo "revision      - Create new Alembic migration (usage: make revision MSG='description')"
	@echo "upgrade       - Upgrade database to head"
	@echo "downgrade     - Downgrade database by one revision"
	@echo "clean         - Remove Python cache files and build artifacts"
	@echo "docker-build  - Build Docker image"
	@echo "docker-up     - Start services with docker-compose"
	@echo "docker-down   - Stop services with docker-compose"

install:
	pip install -r requirements.txt

format:
	black app tests
	isort app tests

lint:
	flake8 app tests --max-line-length=120 --extend-ignore=E203,W503
	ruff check app tests

test:
	pytest tests/ -v --cov=app --cov-report=term-missing

run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

migrate: upgrade

revision:
	@if [ -z "$(MSG)" ]; then \
		echo "Error: MSG is required. Usage: make revision MSG='your migration message'"; \
		exit 1; \
	fi
	alembic revision --autogenerate -m "$(MSG)"

upgrade:
	alembic upgrade head

downgrade:
	alembic downgrade -1

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.coverage" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +

docker-build:
	docker build -t debate-arena:latest .

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down
