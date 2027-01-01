# Switchyard

Switchyard is a webhook delivery platform built with FastAPI and PostgreSQL. It accepts events over HTTP, stores them durably, and delivers them asynchronously to subscribed endpoints with retries, lease-based workers, and attempt history.

## Status

Phase 0 (project foundation) is in progress.

## Setup

Requires Python 3.14+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

## Lint & Format

```bash
uv run ruff check .
uv run ruff format --check .
```

## License

TBD
