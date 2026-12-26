"""Helpers for the tests of an API."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import httpx2
from asgi_lifespan import LifespanManager
from fastapi import FastAPI


@asynccontextmanager
async def open_api_client(app: FastAPI) -> AsyncGenerator[httpx2.AsyncClient]:
    """Open an HTTP client that calls an application in the same process, with no network and no server.

    A test writes an HTTP request and reads an HTTP response, as with a real server. Only the way they travel
    differs: the client hands each request to the application in a Python call.

    The client sends requests only. So 'LifespanManager' runs the startup code of the application first, and its
    shutdown code when the block ends, as a server does.

    A bug in the application fails the test, even though the application answers it with a 500. After that answer,
    Starlette raises the exception again on purpose, so that a server logs it. In production, the server catches
    it. A test has no server, so the exception reaches the test, with its traceback, before the test can read the
    answer.

    A test that must read the 500 answer builds its own client, with 'ASGITransport(raise_app_exceptions=False)'.
    That client ignores the exception and keeps the answer.

    Args:
        app: The application to call.

    Yields:
        The client. A request to the path '/health' reaches the route '/health' of the application.
    """
    async with (
        LifespanManager(app) as manager,
        httpx2.AsyncClient(
            # 'manager.app' is the application together with what its startup code built. A request sent to 'app'
            # itself would not find it.
            transport=httpx2.ASGITransport(app=manager.app),
            # A request needs a full URL, so this value comes before the path that a test gives. No network call is
            # made, so the host name 'test' is never looked up. The value is the one of FastAPI's docs.
            base_url="http://test",
        ) as async_client,
    ):
        yield async_client
