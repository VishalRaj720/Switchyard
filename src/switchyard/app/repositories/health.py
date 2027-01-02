from sqlalchemy.ext.asyncio import AsyncEngine

from switchyard.db import check_db_connection


class HealthRepository:
    def __init__(self, engine: AsyncEngine) -> None:
        self._engine = engine

    async def check_database(self) -> bool:
        return await check_db_connection(self._engine)
