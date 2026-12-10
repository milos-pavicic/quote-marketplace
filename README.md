# SolarMatch Quote Marketplace

Homeowners describe their home once, installers compete with quotes, and the homeowner compares them side by side and accepts one.

Backend: Python 3.12, **FastAPI**, SQLAlchemy 2.0, Alembic and PostgreSQL 16. Frontend: Vue 3, Vite and TypeScript.

## Quick start

### 1. Prerequisites

- **Docker** with **Docker Compose v2** (Docker Desktop includes both). Nothing else runs on your machine: Python, Node and Postgres all run in containers.
- **`make`** is optional. Every `make` command below shows the plain `docker compose` command it runs.

### 2. Get the code and create your `.env`

```bash
git clone https://github.com/milos-pavicic/quote-marketplace.git
cd quote-marketplace
cp .env.example .env
```

Why the copy step: no secrets live in the repository. Local settings (database password, connection URLs) go in `.env`, which Git ignores. `.env.example` is the committed template, and its values work as they are for local use.

### 3. Start everything

```bash
docker compose up --build
```

This starts three services: `db` (Postgres), `backend` (FastAPI) and `frontend` (the Vite dev server). Database migrations run automatically before the backend starts.

The **first start takes a minute or two** while Docker downloads images and installs the Python and Node packages. Later starts take a few seconds.

### 4. Open the app

- **App:** http://localhost:5173
- **API docs** (interactive): http://localhost:8000/docs

The frontend forwards `/api` requests to the backend, so the browser only ever talks to `localhost:5173`.

### 5. Demo data and accounts

```bash
make seed
# without make: docker compose exec backend python -m app.seed
```

**It wipes the database and reloads the demo data**, so it's safe to run again whenever you want a fresh start.

| Email | Password | Role | Try this |
|---|---|---|---|
| homeowner@demo.com | demo1234 | Homeowner | open the CA project, sort its quotes, accept one |
| installer@demo.com | demo1234 | Installer | browse by state, submit, edit or withdraw a quote; see the street address on the won TX project |
| installer2@demo.com | demo1234 | Installer | the competitor: their quote is declined when the homeowner accepts another |

What's in it:
- **CA, open:** three competing quotes, two from `installer` (alternatives) and one from `installer2`.
- **TX, closed:** every status: `installer`'s quote accepted, their alternative declined, another withdrawn; `installer2`'s quote declined.
- **NY and CO, open:** no quotes yet, so installers have something to filter and quote on.

You can also register new accounts from the login page.

### Reset to a clean state

```bash
docker compose down -v
```

`-v` also deletes the database volume, so the next `docker compose up` starts with an empty database.

### Ports

| Port | Service |
|---|---|
| 5173 | frontend (open this one) |
| 8000 | backend API and docs |

Both are published on `127.0.0.1` only, so other machines on your network can't reach them. Postgres isn't published at all: the backend reaches it inside Docker's network.

If a port is already taken on your machine, change the middle number of that service's `ports:` entry in `docker-compose.yml`, e.g. `"127.0.0.1:5174:5173"`, and open the new port.

## Tests and lint

The stack must be running (`docker compose up`).

| What | With make | Without make |
|---|---|---|
| Backend tests | `make test` | `docker compose exec backend pytest` |
| Lint and types | `make lint` | `docker compose exec backend ruff check .`<br>`docker compose exec backend ruff format --check .`<br>`docker compose exec backend mypy app`<br>`docker compose exec frontend npx vue-tsc -b` |

Backend tests run against a real Postgres database, `solarmatch_test`, on the same server as the app database. It's created and migrated automatically on the first test run, and it's always separate from your app data.
