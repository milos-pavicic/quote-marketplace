.PHONY: test lint

test:
	docker compose exec backend pytest

lint:
	docker compose exec backend ruff check .
	docker compose exec backend ruff format --check .
	docker compose exec backend mypy app
	docker compose exec frontend npx vue-tsc -b
