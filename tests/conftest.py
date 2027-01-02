from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient

from switchyard.app.main import create_app


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    app = create_app()
    transport = ASGITransport(app=app)
    async with (
        app.router.lifespan_context(app),
        AsyncClient(transport=transport, base_url="http://testserver") as async_client,
    ):
        yield async_client
