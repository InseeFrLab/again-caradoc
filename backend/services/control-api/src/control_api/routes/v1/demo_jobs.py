"""Demo job route: a first call from a screen of the console front-end to the Control API."""

from uuid import uuid7

from fastapi import APIRouter, status

from control_api.schemas.jobs import JobStartedResponse

router = APIRouter(
    prefix="/demo-jobs",
    tags=[
        "demo-jobs",
    ],
)


@router.post(
    "",
    status_code=status.HTTP_202_ACCEPTED,
)
async def start_demo_job() -> JobStartedResponse:
    """Answer as a route that starts a job does. No job runs yet: the ID belongs to nothing."""
    return JobStartedResponse(job_id=uuid7())
