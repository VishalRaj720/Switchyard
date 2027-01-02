import os
from contextlib import asynccontextmanager

import pytest
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncEngine

from switchyard.config import Settings
from switchyard.db import check_db_connection, create_db_engine, create_session_factory


async def test_health_ready_returns_200_when_db_ok(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def fake_check(_engine: AsyncEngine) -> bool:
        return True

    monkeypatch.setattr("switchyard.app.repositories.health.check_db_connection", fake_check)

    response = await client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


async def test_health_ready_returns_503_when_db_unavailable(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def fake_check(_engine: AsyncEngine) -> bool:
        return False

    monkeypatch.setattr("switchyard.app.repositories.health.check_db_connection", fake_check)

    response = await client.get("/health/ready")

    assert response.status_code == 503
    assert response.json() == {"status": "unavailable", "database": "unavailable"}


async def test_check_db_connection_returns_false_on_error() -> None:
    class FailingEngine:
        @asynccontextmanager
        async def connect(self):
            raise OperationalError("SELECT 1", {}, Exception("connection refused"))
            yield  # pragma: no cover

    result = await check_db_connection(FailingEngine())  # type: ignore[arg-type]

    assert result is False


@pytest.mark.integration
async def test_db_select_one_integration() -> None:
    test_db_url = os.getenv("TEST_DATABASE_URL")
    if not test_db_url:
        pytest.skip("TEST_DATABASE_URL is not set")

    settings = Settings(_env_file=None, environment="test", database_url=test_db_url)
    engine = create_db_engine(settings)
    try:
        assert await check_db_connection(engine) is True
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT 1"))
            assert result.scalar_one() == 1
    finally:
        await engine.dispose()


@pytest.mark.integration
async def test_db_session_rollback_integration() -> None:
    test_db_url = os.getenv("TEST_DATABASE_URL")
    if not test_db_url:
        pytest.skip("TEST_DATABASE_URL is not set")

    settings = Settings(_env_file=None, environment="test", database_url=test_db_url)
    engine = create_db_engine(settings)
    session_factory = create_session_factory(engine)
    try:
        async with session_factory() as session:
            await session.execute(text("CREATE TEMP TABLE tmp_rollback_check (id INT)"))
            await session.execute(text("INSERT INTO tmp_rollback_check VALUES (1)"))
            await session.rollback()

            exists = await session.execute(text("SELECT to_regclass('pg_temp.tmp_rollback_check')"))
            assert exists.scalar_one() is None
    finally:
        await engine.dispose()
