# Developer entry points.
.PHONY: up down reset logs ps check api api-test lint migrate seed test tokens

# 8010: port 8000 is used by the old Ruveqa containers on this machine. Override: make api API_PORT=8020
API_PORT ?= 8010

up:      ## start the local stack and wait until every service is healthy
	docker compose up -d --wait

down:    ## stop the local stack (data kept)
	docker compose down

reset:   ## stop the stack AND delete local data volumes (re-runs DB init on next up)
	docker compose down -v

logs:
	docker compose logs -f

ps:
	docker compose ps

check:   ## T0.2 done-when: health, pgvector, app role without BYPASSRLS, Redis, bucket
	sh infra/scripts/check-local.sh

api:     ## run the API with reload on 127.0.0.1:$(API_PORT)
	cd backend && uv run uvicorn app.main:app --host 127.0.0.1 --port $(API_PORT) --reload --no-access-log

api-test: ## backend tests
	cd backend && uv run pytest

lint:    ## backend lint, format check and types
	cd backend && uv run ruff check . && uv run ruff format --check . && uv run mypy app tests

migrate: ## apply Alembic migrations (Slice 0, T0.4)
	@echo "TODO: cd backend && alembic upgrade head"

seed:    ## load the demo tenant (BRK-220 case)
	@echo "TODO: cd backend && python -m scripts.seed_demo_tenant"

test:    ## run all test suites
	@echo "TODO: backend pytest, frontend vitest, playwright"

tokens:  ## build Signal tokens -> frontend/src/styles/tokens.css
	@echo "TODO: node design-system/scripts/build-tokens.mjs"
