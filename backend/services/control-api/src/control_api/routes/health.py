"""Health route: tells that the service is up."""

from fastapi import APIRouter

from control_api.schemas.health import HealthResponse

router = APIRouter(
    tags=[
        "health",
    ],
)


@router.get("/health")
async def check_health() -> HealthResponse:
    """Tell that the service is up and answers requests. It checks no other component."""
    return HealthResponse(status="ok")
