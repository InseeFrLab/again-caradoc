"""Tests of the shared exception handlers: what a client receives for each kind of error.

The routes below exist only for these tests. Each one fails in the way that one handler covers.
"""

import httpx2
import pytest
from asgi_correlation_id import CorrelationIdMiddleware
from fastapi import APIRouter, FastAPI
from pydantic import BaseModel

from caradoc_core.exceptions.exception_handlers import register_exception_handlers
from caradoc_core.exceptions.exceptions import ConflictError

# ----------------------------------------------------------------------------------------------------------------------
# Routes of the test application ---------------------------------------------------------------------------------------
# ----------------------------------------------------------------------------------------------------------------------

router = APIRouter()


class Source(BaseModel):
    name: str


class Project(BaseModel):
    source: Source


@router.get("/raise-conflict-error")
async def raise_conflict_error() -> None:
    """Raise an error of a family, not the base class 'CaradocError'.

    The base class has the status code and the error code of an unexpected error: 500 and 'internal_error'. So with
    it, the test would not show that the handler takes both from the class of the error.
    """
    raise ConflictError(
        message="A job is already running",
        details={
            "running_job_id": "job-1",
        },
        project_id="project-1",
    )


@router.post("/receive-project")
async def receive_project(project: Project) -> Project:
    """Return the project. FastAPI refuses a request without the name of the source before it calls this function."""
    return project


@router.get("/raise-unexpected-error")
async def raise_unexpected_error() -> None:
    raise RuntimeError("the text of the bug")


# ----------------------------------------------------------------------------------------------------------------------
# Fixtures -------------------------------------------------------------------------------------------------------------
# ----------------------------------------------------------------------------------------------------------------------


@pytest.fixture
def app() -> FastAPI:
    """Build a small application with the shared handlers, set up as in production."""
    application = FastAPI()
    register_exception_handlers(
        app=application,
        is_production=True,
    )
    # The only middleware that the handlers need: it gives each request its ID, which they copy into the body.
    application.add_middleware(CorrelationIdMiddleware)
    application.include_router(router)

    return application


# ----------------------------------------------------------------------------------------------------------------------
# Tests ----------------------------------------------------------------------------------------------------------------
# ----------------------------------------------------------------------------------------------------------------------


async def test_caradoc_error_answers_with_its_status_code_and_its_public_fields(api_client: httpx2.AsyncClient) -> None:
    response = await api_client.get("/raise-conflict-error")

    assert response.status_code == 409
    # The whole body is compared, so a private field such as 'project_id' fails the test if it is sent.
    assert response.json() == {
        "error_code": "conflict",
        "message": "A job is already running",
        "request_id": response.headers["x-request-id"],
        "details": {
            "running_job_id": "job-1",
        },
    }


async def test_invalid_request_answers_422_with_the_path_of_each_invalid_field(api_client: httpx2.AsyncClient) -> None:
    response = await api_client.post(
        "/receive-project",
        json={
            "source": {},
        },
    )

    assert response.status_code == 422
    body = response.json()
    assert body["error_code"] == "validation_error"
    assert body["request_id"] == response.headers["x-request-id"]
    # Only the names of the fields are compared. Their texts are written by pydantic and can change.
    assert list(body["details"]) == ["source.name"]


async def test_unknown_route_answers_404_with_the_http_error_code(api_client: httpx2.AsyncClient) -> None:
    response = await api_client.get("/unknown")

    assert response.status_code == 404
    body = response.json()
    assert body["error_code"] == "http_error"
    assert body["request_id"] == response.headers["x-request-id"]


async def test_unexpected_error_answers_500_without_the_text_of_the_exception(app: FastAPI) -> None:
    # The application answers 500, then raises the exception again, so that a server logs it. A test has no server
    # to catch it: the shared 'api_client' fixture lets it reach the test, which fails before it reads the answer.
    # This client keeps the answer and ignores the exception.
    transport = httpx2.ASGITransport(
        app=app,
        raise_app_exceptions=False,
    )
    async with httpx2.AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client_without_raise:
        response = await client_without_raise.get("/raise-unexpected-error")

    assert response.status_code == 500
    body = response.json()
    assert body["error_code"] == "internal_error"
    assert "the text of the bug" not in response.text
    assert body["request_id"] == response.headers["x-request-id"]
