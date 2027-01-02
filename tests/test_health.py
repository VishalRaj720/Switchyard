from httpx import AsyncClient

from switchyard.app.repositories.health import HealthRepository
from switchyard.app.services.health import HealthService
from switchyard.config import Settings


class FakeHealthRepository(HealthRepository):
    def __init__(self, is_ready: bool) -> None:
        self._is_ready = is_ready

    async def check_database(self) -> bool:
        return self._is_ready


async def test_health_returns_ok(client: AsyncClient) -> None:
    response = await client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "switchyard"
    assert "environment" in body


def test_health_service_liveness() -> None:
    settings = Settings(_env_file=None, app_name="switchyard", environment="test")
    service = HealthService(settings, FakeHealthRepository(is_ready=True))

    assert service.get_liveness() == {
        "status": "ok",
        "service": "switchyard",
        "environment": "test",
    }


async def test_health_service_readiness_ok() -> None:
    settings = Settings(_env_file=None, environment="test")
    service = HealthService(settings, FakeHealthRepository(is_ready=True))

    is_ready, payload = await service.check_readiness()

    assert is_ready is True
    assert payload == {"status": "ok", "database": "ok"}


async def test_health_service_readiness_unavailable() -> None:
    settings = Settings(_env_file=None, environment="test")
    service = HealthService(settings, FakeHealthRepository(is_ready=False))

    is_ready, payload = await service.check_readiness()

    assert is_ready is False
    assert payload == {"status": "unavailable", "database": "unavailable"}
