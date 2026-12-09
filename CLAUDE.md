# SolarMatch Quote Marketplace

Take-home: homeowners post projects, installers quote, homeowners compare and accept one. FastAPI + PostgreSQL backend, Vue 3 + Vite + TypeScript frontend, all in Docker.

## Workflow

- **Never commit or push.** Finish the change, show `git status`, and suggest a commit message. The user commits.
- Write the failing test first, watch it fail, then make it pass.
- The app runs only in Docker. `backend/.venv` and `frontend/node_modules` on the host exist only for the editor. When `requirements.txt` changes, refresh the venv: `cd backend && ~/Library/Python/3.9/bin/uv pip install -r requirements.txt`. When `package.json` changes, run `npm install` in `frontend/` on the host too.

## Commands

| Task | Command |
|---|---|
| Start | `docker compose up --build` (app at http://localhost:5173, API docs at :8000/docs) |
| Backend tests | `make test` (`docker compose exec backend pytest`) |
| Lint and types | `make lint` (ruff check, ruff format --check, mypy, vue-tsc) |
| Reset database | `docker compose down -v` |

## Backend rules

- **Rules live in `app/services/`.** Routers stay thin: parse, call a service, return a schema. Services raise `NotFoundError` or `BusinessRuleError` and never import FastAPI.
- **Transactions:** a service owns its use case's transaction and calls `db.commit()` itself. Routers never touch the database.
- **Access in routes:** a route that needs the user takes it as a parameter (`installer: Installer`). A route that only needs the check uses `dependencies=[Depends(require_role(...))]`.
- **Status codes:** 401 not logged in · 403 wrong role · **404 missing *or not yours*** (scope queries by owner, never a separate ownership check) · 409 wrong state · 422 validation.
- **Every quote change** (create, edit, withdraw, accept) locks the project row first: `SELECT … FOR UPDATE`. The partial unique index `one_winner_per_project` is the backstop; only that constraint maps to 409.
- **Money:** `NUMERIC` in the database, `Decimal` in Python, strings in JSON. Never float.
- **Installers never see `street_address`** unless their quote was accepted. Build installer responses through `project_for_installer`, never from an ORM object directly.
- Enforce rules in the database too (CHECK constraints, unique indexes), not only in Python.
- Synchronous endpoints (`def`), SQLAlchemy 2.0 style.

## Conventions

- Python follows PEP 8: `snake_case` functions and fields, `PascalCase` classes, `StrEnum` with lowercase values.
- **JSON is camelCase.** All schemas inherit `ApiModel` (`alias_generator=to_camel`). Enum values stay lowercase.
- **Naming:** functions start with a verb for what they do (`create_project`, `get_own_project`, `list_open_projects`, `withdraw_quote`); variables and properties are nouns (`project`, `installer_name`). Functions that only compute a value may read like the value (`price_per_watt`).
- **Test naming:** helpers say how they create things: `_post_…` goes through the API, `_prepare_…` builds an object the test saves itself. Test users are named by role, not by person: `owner`, `installer`; with two of a kind, `owner1`/`owner2`, `installer1`/`installer2`.
- Schemas are named `<Entity><Purpose>`, by shape not audience: `ProjectCreate`, `ProjectPublic`, `ProjectDetail`, `QuoteRead`.
- Vue: Composition API, `<style scoped>`, vue-query for server data, Pinia only for the logged-in user. Frontend API types are generated from OpenAPI, never written by hand.

## Style

- The least code that solves the task. No abstractions with one implementation, no options nobody asked for.
- Comments explain *why*, only where the code can't.
- A known limit gets `# shortcut: <limit>, <when to upgrade>`.
