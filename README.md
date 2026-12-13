# SolarMatch Quote Marketplace

Homeowners describe their home once, installers compete with quotes, and the homeowner compares them side by side and accepts one.

Backend: Python 3.12, **FastAPI**, SQLAlchemy 2.0, Alembic and PostgreSQL 16. Frontend: Vue 3, Vite and TypeScript.

## Screenshots

| Homeowner | Installer |
|---|---|
| ![My projects](screenshots/homeowner-projects.jpg) | ![Marketplace](screenshots/installer-marketplace.jpg) |
| ![Comparing quotes](screenshots/homeowner-compare-quotes.jpg) | ![My quotes](screenshots/installer-my-quotes.jpg) |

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
| All tests | `make test` | `docker compose exec backend pytest`<br>`docker compose exec frontend npx vitest run` |
| Lint and types | `make lint` | `docker compose exec backend ruff check .`<br>`docker compose exec backend ruff format --check .`<br>`docker compose exec backend mypy app`<br>`docker compose exec frontend npx eslint . --max-warnings 0`<br>`docker compose exec frontend npx vue-tsc -b` |
| Regenerate API types | `make gen-api` | run after changing a backend schema; `make lint` fails if you forget |

Backend tests run against a real Postgres database, `solarmatch_test`, on the same server as the app database. It's created and migrated automatically on the first test run, and it's always separate from your app data.

What the tests cover: the rules from the brief (only your own data, the hidden address, one winner, closed projects take no quotes, price per watt, refusing nonsense values), the database constraints on their own, and two accepts at the same time. The frontend tests cover the route guard and money formatting.

## Decisions and trade-offs

- **FastAPI, not Django.** Typed response models make the address rule visible in the code: installers get `ProjectPublic`, which has no address field. Transactions and locks are written out directly. Cost: no admin and no built-in auth, so login is hand-written.
- **Rules live in services, and in the database too.** Routers only parse and return. Services check the rules and own the transaction. The database repeats what it can: CHECK constraints (no 0 kW, no negative price) and a partial unique index, `one_winner_per_project`, so two accepted quotes on one project are impossible even if the code has a bug.
- **A row lock for every quote change.** Create, edit, withdraw and accept all start with `SELECT ... FOR UPDATE` on the project. A second request waits until the first commits, then sees the new state (for example "Project is closed"). Without the lock, two accepts at once can both succeed, and the second silently overwrites the first winner; the unique index can't catch that, because only one quote is accepted at any moment. `test_second_accept_waits_for_the_first` proves the lock.
- **404, not 403, for other people's records.** Queries are scoped to the user (`WHERE owner_id = me`), so a project that isn't yours looks the same as one that doesn't exist. This doesn't reveal which IDs exist. 403 is only for the wrong role (a homeowner calling an installer endpoint).
- **Money is exact.** `NUMERIC` in Postgres, `Decimal` in Python, strings in JSON. The frontend never does money math: it sends 2-decimal strings and only turns values into numbers for display. Price per watt is computed in the backend.
- **Session cookie, not JWT.** Sessions live in a database table, so logout really ends them. The cookie is `HttpOnly` (JavaScript can't read it) and `SameSite=Lax` (blocks cross-site form posts). Passwords are hashed with argon2. Sessions last 7 days.
- **Generated API types.** `make gen-api` turns the backend's OpenAPI schema into TypeScript types, so a backend change breaks the frontend type check instead of the running app.
- **Frontend validation repeats the backend's rules** for instant feedback (vee-validate). The backend still checks every request on its own.
- **An ended session sends you to login.** If the session expires or the database is reset while a page is open, any 401 reloads the app at `/login`.

### Choices where the brief was silent

- **Withdrawn quotes** are hidden from the homeowner and can't be edited or brought back.
- **After a project closes,** only installers who quoted on it can still open it. The winner sees the street address; everyone else sees ZIP and state.
- **Sorting** works on every column of the comparison table, not only the three the brief names. Ties keep the oldest quote first.
- **Registering with a taken email** returns 409 "Email already registered", so it reveals that an account exists. Hiding that needs email verification, which is out of scope. The usual mitigation is rate limiting on register and login.
- **Projects can't be edited or cancelled** after posting.

## Left out, or what I'd do next

- Rate limiting on login and register.
- Pagination: every list returns everything, which is fine for demo-sized data.
- Project cancellation, quote expiry, messaging between homeowner and installer, installer reviews.
- A cleanup job for expired sessions, and sessions that extend while you use the app.
- Email notifications when a quote is accepted or declined.

## Time spent

TODO: about 8-9 hours over six days (8–13 December).

## AI use

I used Claude Code as a pair programmer. I set the direction and decided what was worth testing; it wrote most first drafts of code and tests, one task at a time. I reviewed every change before committing it, tested the app by hand, and asked for explanations of anything I didn't fully understand. I can explain and change every line.
