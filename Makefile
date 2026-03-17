.PHONY: help ruff ruff-fix mypy test

help:  ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*##' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  %-12s %s\n", $$1, $$2}'

ruff:  ## Run ruff linter
	ruff check src/ tests/

ruff-fix:  ## Run ruff with auto-fix
	ruff check --fix src/ tests/

mypy:  ## Run mypy type checker
	mypy

test:  ## Run ruff, mypy, then pytest (stops on first failure)
	ruff check src/ tests/ && mypy && pytest
