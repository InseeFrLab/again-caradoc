"""Fixtures shared by the tests of the Control API."""

from collections.abc import AsyncGenerator

import httpx2
import pytest
from fastapi import FastAPI

from caradoc_testing.api import open_api_client
from control_api.application import create_application


@pytest.fixture
def app() -> FastAPI:
    """Build the Control API as it runs in production, for one test."""
    return create_application(
        is_production=True,
        access_log_excluded_path_prefixes=(),
    )


@pytest.fixture
async def api_client(app: FastAPI) -> AsyncGenerator[httpx2.AsyncClient]:
    """Give an HTTP client that calls the application of the 'app' fixture, with no server."""
    async with open_api_client(app) as async_client:
        yield async_client
