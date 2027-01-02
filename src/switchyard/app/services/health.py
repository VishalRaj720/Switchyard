from switchyard.app.repositories.health import HealthRepository
from switchyard.config import Settings


class HealthService:
    def __init__(self, settings: Settings, health_repo: HealthRepository) -> None:
        self._settings = settings
        self._health_repo = health_repo

    def get_liveness(self) -> dict[str, str]:
        return {
            "status": "ok",
            "service": self._settings.app_name,
            "environment": self._settings.environment,
        }

    async def check_readiness(self) -> tuple[bool, dict[str, str]]:
        is_ready = await self._health_repo.check_database()
        if not is_ready:
            return False, {"status": "unavailable", "database": "unavailable"}
        return True, {"status": "ok", "database": "ok"}
