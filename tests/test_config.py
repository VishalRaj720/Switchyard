import pytest
from pydantic import ValidationError

from switchyard.config import Settings, get_settings


def test_default_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in (
        "APP_NAME",
        "ENVIRONMENT",
        "LOG_LEVEL",
        "DATABASE_URL",
        "DB_POOL_SIZE",
        "DB_MAX_OVERFLOW",
        "DB_POOL_TIMEOUT_SECONDS",
        "DB_ECHO",
    ):
        monkeypatch.delenv(key, raising=False)

    settings = Settings(_env_file=None)

    assert settings.app_name == "switchyard"
    assert settings.environment == "local"
    assert settings.log_level == "INFO"
    assert settings.database_url.startswith("postgresql+asyncpg://")
    assert settings.db_pool_size == 5
    assert settings.db_max_overflow == 10
    assert settings.db_echo is False


def test_env_overrides(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ENVIRONMENT", "test")
    monkeypatch.setenv("LOG_LEVEL", "debug")
    monkeypatch.setenv("DATABASE_URL", "postgresql+asyncpg://user:pass@db:5432/custom")
    monkeypatch.setenv("DB_POOL_SIZE", "12")
    monkeypatch.setenv("DB_ECHO", "true")

    settings = Settings(_env_file=None)

    assert settings.environment == "test"
    assert settings.log_level == "DEBUG"
    assert settings.database_url == "postgresql+asyncpg://user:pass@db:5432/custom"
    assert settings.db_pool_size == 12
    assert settings.db_echo is True


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("environment", "staging"),
        ("log_level", "VERBOSE"),
        ("database_url", "sqlite:///tmp/test.db"),
        ("database_url", "postgresql://user:pass@localhost:5432/db"),
        ("db_pool_size", 0),
        ("db_max_overflow", -1),
        ("db_pool_timeout_seconds", 0),
    ],
)
def test_invalid_settings_rejected(field: str, value: object) -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **{field: value})


def test_get_settings_caches_instance(monkeypatch: pytest.MonkeyPatch) -> None:
    get_settings.cache_clear()
    try:
        monkeypatch.setenv("APP_NAME", "first")
        first = get_settings()
        monkeypatch.setenv("APP_NAME", "second")
        assert get_settings() is first
        assert first.app_name == "first"

        get_settings.cache_clear()
        updated = get_settings()
        assert updated.app_name == "second"
    finally:
        get_settings.cache_clear()
