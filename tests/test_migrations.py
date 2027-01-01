import os
import subprocess
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _run_alembic(*args: str, database_url: str) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["DATABASE_URL"] = database_url
    return subprocess.run(
        [sys.executable, "-m", "alembic", *args],
        cwd=PROJECT_ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )


def test_alembic_config_loads_single_head() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "alembic", "heads"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    heads = [line for line in result.stdout.splitlines() if line.strip()]
    assert len(heads) == 1
    assert "0001_baseline" in heads[0]


@pytest.mark.integration
def test_alembic_upgrade_downgrade_round_trip() -> None:
    test_db_url = os.getenv("TEST_DATABASE_URL")
    if not test_db_url:
        pytest.skip("TEST_DATABASE_URL is not set")

    _run_alembic("upgrade", "head", database_url=test_db_url)
    current = _run_alembic("current", database_url=test_db_url)
    assert "0001_baseline" in current.stdout

    _run_alembic("downgrade", "base", database_url=test_db_url)
    _run_alembic("upgrade", "head", database_url=test_db_url)
    final_current = _run_alembic("current", database_url=test_db_url)
    assert "0001_baseline" in final_current.stdout
