# Developer entry points. Targets are stubs until Slice 0.
.PHONY: up down logs migrate seed test tokens

up:      ## start the local stack
	docker compose up -d

down:    ## stop the local stack
	docker compose down

logs:
	docker compose logs -f

migrate: ## apply Alembic migrations (Slice 0)
	@echo "TODO: cd backend && alembic upgrade head"

seed:    ## load the demo tenant (BRK-220 case)
	@echo "TODO: cd backend && python -m scripts.seed_demo_tenant"

test:    ## run all test suites
	@echo "TODO: backend pytest, frontend vitest, playwright"

tokens:  ## build Signal tokens -> frontend/src/styles/tokens.css
	@echo "TODO: node design-system/scripts/build-tokens.mjs"
