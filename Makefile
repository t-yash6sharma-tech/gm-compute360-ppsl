.PHONY: lint format test check clean typecheck release lock

lint:
	ruff check src/ tests/

format:
	ruff format src/ tests/
	ruff check --fix src/ tests/

test:
	pytest tests/ -v --tb=short

coverage:
	pytest tests/ --cov=src --cov-report=term-missing --cov-report=html

check: lint test

typecheck:
	mypy src/

lock:
	pip-compile --strip-extras --output-file=requirements.lock pyproject.toml
	pip-compile --strip-extras --extra=dev --output-file=requirements-dev.lock pyproject.toml

clean:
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
