from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from switchyard import __version__
from switchyard.app.controllers import health
from switchyard.app.repositories.health import HealthRepository
from switchyard.app.services.health import HealthService
from switchyard.config import Settings, get_settings
from switchyard.db import create_db_engine, create_session_factory


def create_app(settings: Settings | None = None) -> FastAPI:
    cfg = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        engine = create_db_engine(cfg)
        app.state.settings = cfg
        app.state.engine = engine
        app.state.session_factory = create_session_factory(engine)
        app.state.health_service = HealthService(cfg, HealthRepository(engine))
        try:
            yield
        finally:
            await engine.dispose()

    app = FastAPI(
        title=cfg.app_name,
        version=__version__,
        lifespan=lifespan,
    )
    app.include_router(health.router)
    return app


app = create_app()
