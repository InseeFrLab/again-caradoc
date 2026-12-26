"""Fixtures shared by the tests of 'caradoc-core'."""

from collections.abc import AsyncGenerator

import httpx2
import pytest
from fastapi import FastAPI

from caradoc_testing.api import open_api_client


@pytest.fixture
async def api_client(app: FastAPI) -> AsyncGenerator[httpx2.AsyncClient]:
    """Give an HTTP client that calls the application of the 'app' fixture, with no server.

    This file has no 'app' fixture: 'caradoc-core' has no application of its own, so each test file builds the small
    one it needs.
    """
    async with open_api_client(app) as async_client:
        yield async_client
