# Switchyard

Switchyard is a webhook delivery platform built with FastAPI and PostgreSQL. It accepts events over HTTP, stores them durably, and delivers them asynchronously to subscribed endpoints with retries, lease-based workers, and attempt history.

## Status

Phase 0 (project foundation) is in progress.

## Setup

Requires Python 3.14+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
cp .env.example .env
```

## Local PostgreSQL

```bash
docker compose up -d postgres
docker compose ps
```

To stop PostgreSQL (keeping data):

```bash
docker compose down
```

To reset the database volume (destroys local data):

```bash
docker compose down -v
```

A dedicated `switchyard_test` database is created automatically on first startup for running database and migration tests.

## Database Migrations

```bash
uv run alembic upgrade head
uv run alembic current
uv run alembic revision --autogenerate -m "describe change"
uv run alembic downgrade -1
```

## Run the API

```bash
uv run uvicorn switchyard.main:app --reload
```

Check liveness and database readiness:

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/health/ready
```

## Lint & Format

```bash
uv run ruff check .
uv run ruff format --check .
```

## License

TBD
