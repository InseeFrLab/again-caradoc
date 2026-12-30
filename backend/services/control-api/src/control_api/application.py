"""Builds the FastAPI application of the Control API."""

from typing import Any

from asgi_correlation_id import CorrelationIdMiddleware
from fastapi import FastAPI, status

from caradoc_core.exceptions.exception_handlers import register_exception_handlers
from caradoc_core.middlewares.request_logging import RequestLoggingMiddleware
from caradoc_core.schemas.error_response import ErrorResponse
from control_api.routes import health, v1


def create_application(
    is_production: bool,
    access_log_excluded_path_prefixes: tuple[str, ...],
) -> FastAPI:
    """Build the FastAPI application of the Control API.

    Args:
        is_production: Whether the service runs in production.
        access_log_excluded_path_prefixes: Path prefixes of the requests to leave out of the access log.

    Returns:
        The application, with its exception handlers, its middlewares and its routes.
    """
    # FastAPI documents its own body for a 422. Ours is 'ErrorResponse', which the exception handlers write.
    # The dict has a declared type because PyCharm rejects the same dict when it is written inside the call.
    responses: dict[int | str, dict[str, Any]] = {
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": ErrorResponse,
        },
    }
    app = FastAPI(
        title="Control API",
        responses=responses,
        # The front-end client is generated from the OpenAPI schema, and names a hook after the ID of its route.
        # By default, FastAPI builds that ID from the function, the path and the method. The function's name alone gives
        # a short hook name: 'start_demo_job' gives 'useStartDemoJob'.
        generate_unique_id_function=lambda route: route.name,
    )

    register_exception_handlers(
        app=app,
        is_production=is_production,
    )

    # The order matters. 'CorrelationIdMiddleware' is added last, so it wraps 'RequestLoggingMiddleware': the
    # request ID exists when the first line is logged.
    app.add_middleware(
        RequestLoggingMiddleware,
        access_log_excluded_path_prefixes=access_log_excluded_path_prefixes,
    )
    app.add_middleware(CorrelationIdMiddleware)

    app.include_router(health.router)
    app.include_router(v1.router)

    return app
