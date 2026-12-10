.PHONY: test lint seed gen-api check-api

test:
	docker compose exec backend pytest
	docker compose exec frontend npx vitest run

lint: check-api
	docker compose exec backend ruff check .
	docker compose exec backend ruff format --check .
	docker compose exec backend mypy app
	docker compose exec frontend npx eslint . --max-warnings 0
	docker compose exec frontend npx vue-tsc -b

# Wipes the database and loads demo data.
seed:
	docker compose exec backend python -m app.seed

OPENAPI = python -c 'import json; from app.main import app; print(json.dumps(app.openapi(), indent=2))'

# Regenerate the frontend's API types from the backend schemas. Run after changing a schema.
# shortcut: package.json overrides openapi-typescript's typescript ^5 peer (it works with 6);
# drop the override once openapi-typescript supports TypeScript 6.
gen-api:
	docker compose exec -T backend $(OPENAPI) > frontend/openapi.json
	docker compose exec frontend npx openapi-typescript openapi.json -o src/api/schema.d.ts

# Fails when a backend schema changed but `make gen-api` wasn't run.
check-api:
	docker compose exec -T backend $(OPENAPI) | diff - frontend/openapi.json
	docker compose exec frontend sh -c "npx openapi-typescript openapi.json -o /tmp/schema.d.ts && diff /tmp/schema.d.ts src/api/schema.d.ts"
