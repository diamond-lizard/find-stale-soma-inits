.PHONY: help ruff ruff-fix mypy test

help:  ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*##' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  %-12s %s\n", $$1, $$2}'

ruff:  ## Run ruff linter
	uv run ruff check src/ tests/

ruff-fix:  ## Run ruff with auto-fix
	uv run ruff check --fix src/ tests/

mypy:  ## Run mypy type checker
	uv run mypy

test:  ## Run ruff, mypy, then pytest (stops on first failure)
	uv run ruff check src/ tests/ && uv run mypy && uv run pytest
