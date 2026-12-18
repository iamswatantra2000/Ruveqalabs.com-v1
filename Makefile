# Developer entry points.
.PHONY: up down reset logs ps check api api-test lint migrate migrate-down migration seed reminders test web web-install web-check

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
	cd backend && uv run ruff check . && uv run ruff format --check . && uv run mypy app tests migrations scripts

migrate: ## apply all migrations to the dev database (owner role)
	cd backend && uv run alembic upgrade head

migrate-down: ## roll back the last migration on the dev database
	cd backend && uv run alembic downgrade -1

migration: ## new migration from model changes: make migration m="add capa tasks"
	cd backend && uv run alembic revision --autogenerate -m "$(m)"

seed:    ## load the fake demo tenants (demo + other) into the dev database
	cd backend && uv run python -m scripts.seed_demo_tenant

reminders: ## email the owners of late actions once a day: make reminders w=demo
	cd backend && uv run python -m scripts.send_reminders --workspace "$(w)"

test:    ## what CI runs: backend lint + types + tests (needs `make up`), frontend checks + build
	$(MAKE) lint api-test web-check

web-install: ## install frontend dependencies (exact versions from package-lock.json)
	cd frontend && npm ci

web:     ## run the web app with hot reload on http://localhost:3000
	cd frontend && npm run dev

web-check: ## frontend types, lint, no raw colours, production build
	cd frontend && npm run check
