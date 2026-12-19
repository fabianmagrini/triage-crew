# One entry point for humans, agents and CI. `make check` is the definition of "green".
UV ?= uv
RUN := $(UV) run --frozen

.DEFAULT_GOAL := help
.PHONY: help install run check lint format typecheck test test-live lock clean

help: ## List targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-10s %s\n", $$1, $$2}'

install: ## Create .venv and install the locked dependencies (incl. dev tools)
	$(UV) sync --frozen

run: ## Run the service with settings from .env
	$(RUN) --env-file .env python -m triage_crew

check: lint typecheck test ## Everything CI runs: lint, format check, types, offline tests

lint: ## Ruff lint and format check
	$(RUN) ruff check .
	$(RUN) ruff format --check .

format: ## Apply Ruff formatting and safe fixes
	$(RUN) ruff format .
	$(RUN) ruff check --fix .

typecheck: ## mypy --strict on src/
	$(RUN) mypy

test: ## Offline tests (no network, no keys)
	$(RUN) pytest -q

test-live: ## Live tests against a real model: spends tokens, needs .env with a provider key
	TRIAGE_CREW_LIVE=1 $(RUN) --env-file .env pytest -q -m live

lock: ## Re-resolve dependencies into uv.lock
	$(UV) lock

clean: ## Remove caches
	rm -rf .mypy_cache .ruff_cache .pytest_cache
