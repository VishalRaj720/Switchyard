# Switchyard

Switchyard is a webhook delivery platform built with FastAPI and PostgreSQL. It accepts events over HTTP, stores them durably, and delivers them asynchronously to subscribed endpoints with retries, lease-based workers, and attempt history.

## Current Status

Project foundation is in place:

- Python 3.14+, `uv`, and `ruff`
- Typed runtime settings via `pydantic-settings`
- Docker Compose for local PostgreSQL 16 and the FastAPI app container (no Redis or external broker)
- FastAPI app with `GET /health` (liveness) and `GET /health/ready` (database readiness)
- Async SQLAlchemy 2.x engine and session factory
- Async Alembic migrations with baseline revision
- `pytest` unit and PostgreSQL integration test setup
- GitHub Actions CI workflow

## Quickstart

Requires Python 3.14+, [uv](https://docs.astral.sh/uv/), and Docker.

```bash
uv sync
cp .env.example .env
docker compose up -d postgres
uv run alembic upgrade head
uv run uvicorn switchyard.app.main:app --reload
```

Docker Compose maps PostgreSQL to host port `5433` by default to avoid conflicting with a local PostgreSQL install on `5432`. If needed, override `POSTGRES_PORT`, `DATABASE_URL`, and `TEST_DATABASE_URL` in `.env`.

Check liveness and database readiness:

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/health/ready
```

## Common Commands

### Local Docker Stack

Run both PostgreSQL and the API in Docker:

```bash
docker compose up -d --build
docker compose exec api alembic upgrade head
docker compose ps
docker compose down        # stop, keep data
docker compose down -v     # stop and wipe local data volume
```

Or run PostgreSQL only while developing the API locally:

```bash
docker compose up -d postgres
```

A dedicated `switchyard_test` database is created on first volume initialization for database and migration tests.

### Database Migrations

```bash
uv run alembic upgrade head
uv run alembic current
uv run alembic revision --autogenerate -m "describe change"
uv run alembic downgrade -1
```

### Tests

Unit tests run without PostgreSQL:

```bash
uv run pytest -v
```

To run PostgreSQL integration and migration tests locally, set `TEST_DATABASE_URL` (pointing to `switchyard_test`, not your dev database):

```powershell
$env:TEST_DATABASE_URL = "postgresql+asyncpg://switchyard:switchyard@localhost:5433/switchyard_test"
uv run pytest -v
```

```bash
TEST_DATABASE_URL="postgresql+asyncpg://switchyard:switchyard@localhost:5433/switchyard_test" uv run pytest -v
```

### Lint & Format

```bash
uv run ruff check .
uv run ruff format --check .
```

## License

TBD
