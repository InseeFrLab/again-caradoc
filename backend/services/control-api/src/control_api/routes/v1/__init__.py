"""The routes of version 1 of the Control API, under the prefix that they all share."""

from fastapi import APIRouter

from control_api.routes.v1 import demo_jobs

router = APIRouter(prefix="/v1/control")

router.include_router(demo_jobs.router)
