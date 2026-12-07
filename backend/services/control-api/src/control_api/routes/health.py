"""Health route: tells that the service is up."""

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(
    tags=[
        "health",
    ],
)


class HealthResponse(BaseModel):
    """The body of the health response.

    Attributes:
        status: Always "ok": a service that is down does not answer at all.
    """

    status: Literal["ok"]


@router.get("/health")
async def check_health() -> HealthResponse:
    """Tell that the service is up and answers requests. It checks no other component."""
    return HealthResponse(status="ok")
