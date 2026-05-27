.PHONY: test test-cache test-integration test-all

# Все тесты
test-all:
	pytest tests/ -v

# Только интеграционные тесты
test-integration:
	pytest tests/test_integration.py -v

# Только тесты кеша
test-cache:
	pytest tests/test_cache.py -v -s

# Тесты с отчетом о покрытии
test-coverage:
	pytest tests/ -v --cov=app --cov-report=term --cov-report=html

# Запуск тестов внутри Docker
test-docker:
	docker compose exec app pytest tests/ -v

# Запуск конкретного теста
test-single:
	pytest tests/$(TEST) -v

# Linting commands
lint-black:
	black --check app/ tests/

format-black:
	black app/ tests/

lint-flake8:
	flake8 app/ tests/

lint-isort:
	isort --check-only app/ tests/

format-isort:
	isort app/ tests/

lint-mypy:
	mypy app/

lint-all: lint-black lint-flake8 lint-isort lint-mypy

format-all: format-black format-isort

lint-ci:
	black --check --diff app/ tests/
	flake8 app/ tests/
	isort --check-only --diff app/ tests/

.PHONY: lint-black format-black lint-flake8 lint-isort format-isort lint-mypy lint-all format-all lint-ci

# Simplified linting (no strict errors)
lint:
	black --check app/ tests/ --line-length 100
	isort --check-only app/ tests/ --line-length 100

format:
	black app/ tests/ --line-length 100
	isort app/ tests/ --line-length 100

lint-strict:
	black --check app/ tests/ --line-length 100
	isort --check-only app/ tests/ --line-length 100
	flake8 app/ --max-line-length=100 --extend-ignore=E203,W503,E722,F401,F541
	mypy app/ --ignore-missing-imports --allow-untyped-decorators

.PHONY: lint format lint-strict
