.PHONY: test lint seed

test:
	docker compose exec backend pytest

lint:
	docker compose exec backend ruff check .
	docker compose exec backend ruff format --check .
	docker compose exec backend mypy app
	docker compose exec frontend npx vue-tsc -b

# Wipes the database and loads demo data.
seed:
	docker compose exec backend python -m app.seed
