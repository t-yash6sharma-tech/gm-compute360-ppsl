.PHONY: help lint format test check clean typecheck release lock audit docker

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

lint: ## Run linting and format checks
	ruff check src/ tests/
	ruff format --check src/ tests/

format: ## Auto-format and auto-fix code
	ruff format src/ tests/
	ruff check --fix src/ tests/

test: ## Run test suite
	pytest tests/ -v --tb=short

coverage: ## Run tests with coverage report
	pytest tests/ --cov=src --cov-report=term-missing --cov-report=html --cov-fail-under=80

check: lint typecheck test ## Run all checks (lint + typecheck + test)

typecheck: ## Run mypy type checking
	mypy src/

audit: ## Run dependency vulnerability scan and SAST
	pip-audit
	bandit -r src/

lock: ## Generate dependency lock files
	pip-compile --strip-extras --output-file=requirements.lock pyproject.toml
	pip-compile --strip-extras --extra=dev --output-file=requirements-dev.lock pyproject.toml

docker: ## Build Docker image
	docker build -t gm-compute360:latest .

clean: ## Remove build artifacts and caches
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf htmlcov/ .coverage .mypy_cache/

# Bump version, update changelog, commit, tag, and push.
# Usage:
#   make release BUMP=patch   (default)
#   make release BUMP=minor
#   make release BUMP=major
BUMP ?= patch
CURRENT_VERSION := $(shell cat VERSION)

release:
	@echo "Current version: $(CURRENT_VERSION)"
	@echo "Bump type: $(BUMP)"
	@python3 scripts/bump_version.py $(BUMP)
	@NEW_VERSION=$$(cat VERSION); \
	  git add VERSION CHANGELOG.md pyproject.toml; \
	  git commit -m "docs: release v$$NEW_VERSION"; \
	  git tag -a "v$$NEW_VERSION" -m "release v$$NEW_VERSION"; \
	  echo ""; \
	  echo "Tagged v$$NEW_VERSION. Push with:"; \
	  echo "  git push origin HEAD --tags"
