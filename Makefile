# Developer entry points.
.PHONY: up down reset logs ps check migrate seed test tokens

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

migrate: ## apply Alembic migrations (Slice 0, T0.4)
	@echo "TODO: cd backend && alembic upgrade head"

seed:    ## load the demo tenant (BRK-220 case)
	@echo "TODO: cd backend && python -m scripts.seed_demo_tenant"

test:    ## run all test suites
	@echo "TODO: backend pytest, frontend vitest, playwright"

tokens:  ## build Signal tokens -> frontend/src/styles/tokens.css
	@echo "TODO: node design-system/scripts/build-tokens.mjs"
