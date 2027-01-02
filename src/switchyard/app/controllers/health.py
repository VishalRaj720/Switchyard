from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import JSONResponse

from switchyard.app.services.health import HealthService

router = APIRouter(tags=["health"])


def get_health_service(request: Request) -> HealthService:
    return request.app.state.health_service


@router.get("/health")
async def health(
    service: Annotated[HealthService, Depends(get_health_service)],
) -> dict[str, str]:
    return service.get_liveness()


@router.get("/health/ready", response_model=None)
async def health_ready(
    service: Annotated[HealthService, Depends(get_health_service)],
) -> JSONResponse | dict[str, str]:
    is_ready, payload = await service.check_readiness()
    if not is_ready:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=payload,
        )
    return payload
