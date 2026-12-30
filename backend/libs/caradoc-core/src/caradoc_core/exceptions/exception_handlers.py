"""Exception handlers shared by the FastAPI services.

Each handler turns an exception into the same JSON body, 'ErrorResponse', with the right HTTP status code.

The rest of this docstring is about how Starlette works inside. FastAPI is built on Starlette, which decides
where each handler runs, and some choices made in this file only make sense once that is known.

Starlette keeps the handlers in two of its own middlewares:
- 'ServerErrorMiddleware', the outermost middleware, holds the 'Exception' handler.
- 'ExceptionMiddleware', the innermost one, holds every other handler. It picks the handler registered for
  the most specific class of the exception raised.
Our own middlewares, ex: 'CorrelationIdMiddleware', sit between these two.

Three things follow:
- The 'Exception' handler is a last resort: an exception that matches another handler never reaches it.
- The handlers held by 'ExceptionMiddleware' log the exception themselves. For Starlette the exception is
  then handled: it stops there.
- The 'Exception' handler differs on two points:
  - It does not log. 'ServerErrorMiddleware' sends its response, then raises the exception again, on
    purpose, so that the server logs it. A log in the handler would write the same error twice.
  - It adds the request ID header itself. Its response is sent from outside our own middlewares, so
    'CorrelationIdMiddleware' never sees it.
"""

from typing import Any

import structlog
from asgi_correlation_id import correlation_id
from asgi_correlation_id.middleware import CorrelationIdMiddleware
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from caradoc_core.exceptions.exceptions import CaradocError
from caradoc_core.schemas.error_response import ErrorResponse

logger = structlog.stdlib.get_logger(__name__)

# The errors Starlette raises itself, ex: an unknown route or a wrong method, are not errors of our own, so
# they all get this one code. A client tells them apart with the status code.
HTTP_ERROR_CODE = "http_error"


def _log_error(
    event: str,
    status_code: int,
    logged_fields: dict[str, Any],
) -> None:
    """Log an error at the level that matches its status code: an error for 5xx, a warning for 4xx.

    A client error (4xx) is expected traffic. Logged as an error, it would hide the real failures and make an
    alert on the error rate useless.

    Args:
        event: The name of the log event, usually the error code.
        status_code: The HTTP status code the client receives.
        logged_fields: The fields to add to the log. They come as one dict, never as keyword arguments, so that
            a field named like one of ours cannot break the call.
    """
    logger_method = logger.error if status_code >= status.HTTP_500_INTERNAL_SERVER_ERROR else logger.warning

    # 'status_code' and 'event' come last, so they win over a field of the same name in 'logged_fields'.
    # 'event' is passed as a key too: it is the name of the first parameter of a structlog log method, so
    # passing it by position next to a field named 'event' would raise a TypeError inside the handler.
    fields: dict[str, Any] = {
        **logged_fields,
        "status_code": status_code,
        "event": event,
    }

    logger_method(**fields)


def log_and_build_caradoc_error_response(exception: CaradocError) -> ErrorResponse:
    """Log an error we raised on purpose and build its error response.

    Args:
        exception: The error we raised.

    Returns:
        The error response to send to the client.
    """
    # The context comes first, so the fields of the exception win over a context key of the same name.
    # The details are logged too: they are public anyway, and a support question can then be answered from the
    # log alone.
    _log_error(
        event=exception.error_code,
        status_code=exception.status_code,
        logged_fields={
            **exception.context,
            "exception_type": type(exception).__name__,
            "message": exception.message,
            "details": exception.details,
        },
    )

    return ErrorResponse(
        error_code=exception.error_code,
        message=exception.message,
        request_id=correlation_id.get(),
        details=exception.details,
    )


def _build_unexpected_error_response(
    exception: Exception,
    is_production: bool,
) -> ErrorResponse:
    """Build the error response of an unexpected error, without logging it.

    Args:
        exception: The unexpected error.
        is_production: Whether the service runs in production. The response then holds a fixed sentence, never
            the text of the exception, which can reveal how the service works inside.

    Returns:
        The error response to send to the client.
    """
    return ErrorResponse(
        error_code="internal_error",
        message=(
            # In production, we return a fixed sentence
            "An unexpected error occurred"
            if is_production
            # In dev, we return the type and the text of the exception, for debugging
            else f"{type(exception).__name__}: {exception}"
        ),
        request_id=correlation_id.get(),
    )


def log_and_build_unexpected_error_response(
    exception: Exception,
    is_production: bool = True,
) -> ErrorResponse:
    """Log an unexpected error and build its error response.

    It is meant for an error caught inside a response stream. Such an error is sent to the client as an event
    and is never raised up to the server, so nobody else logs it. An unexpected error raised outside a stream
    needs no call: the 'Exception' handler answers, and the server logs.

    Args:
        exception: The unexpected error.
        is_production: Whether the service runs in production. The response then holds a fixed sentence, never
            the text of the exception, which can reveal how the service works inside.

    Returns:
        The error response to send to the client.
    """
    _log_error(
        event="internal_error",
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        logged_fields={
            "exception_type": type(exception).__name__,
            "message": str(exception),
            # We pass the exception, so that its traceback is logged
            "exc_info": exception,
        },
    )

    return _build_unexpected_error_response(
        exception=exception,
        is_production=is_production,
    )


def register_exception_handlers(
    app: FastAPI,
    is_production: bool,
) -> None:
    """Register the shared exception handlers on a FastAPI application.

    Args:
        app: The FastAPI application.
        is_production: Whether the service runs in production.
    """

    @app.exception_handler(CaradocError)
    async def handle_caradoc_error(
        _: Request,
        exception: CaradocError,
    ) -> JSONResponse:
        """Handle the errors we raise on purpose: 'CaradocError' and its subclasses.

        The status code, the error code, the message and the headers come from the exception.

        Args:
            _: The HTTP request (unused, required by FastAPI).
            exception: The error we raised.

        Returns:
            The error response.
        """
        error_response = log_and_build_caradoc_error_response(exception)

        return JSONResponse(
            status_code=exception.status_code,
            # 'mode="json"' turns the values JSON does not know into text, ex: a UUID or a date in the details.
            # Without it, such a value would make this handler fail, and the client would get a 500.
            content=error_response.model_dump(
                mode="json",
                exclude_none=True,
            ),
            headers=dict(exception.headers),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_request_validation_error(
        _: Request,
        exception: RequestValidationError,
    ) -> JSONResponse:
        """Handle a request that does not match what its route expects.

        FastAPI raises 'RequestValidationError' before it calls the route. The details hold one entry per
        invalid field, which a form can show next to that field.

        Args:
            _: The HTTP request (unused, required by FastAPI).
            exception: The validation error raised by FastAPI.

        Returns:
            The error response.
        """
        # One entry per invalid field, ex: {"address.city": "Field required"}
        details: dict[str, str] = {}

        for error in exception.errors():
            # 'loc' starts with the part of the request the value was read from, then gives the path of the
            # field, ex: ("body", "address", "city"). The client only needs the path: "address.city".
            request_part, *field_path = error["loc"]

            # Two errors are about the body as a whole, not about one field: a missing body, where 'loc' is
            # ("body",), and a body that is not valid JSON, where 'loc' ends with the position of the fault in
            # the text. Both are filed under the name of the request part: "body".
            is_whole_part_error = not field_path or error["type"] == "json_invalid"

            field = str(request_part) if is_whole_part_error else ".".join(str(item) for item in field_path)
            details[field] = error["msg"]

        # We log the names of the invalid fields, never their values, which can hold personal data
        _log_error(
            event="validation_error",
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            logged_fields={
                "fields": list(details.keys()),
            },
        )

        error_response = ErrorResponse(
            # Not 'invalid_input', the code of 'InvalidInputError': they are two cases.
            # - Here, FastAPI refused the request before the route ran, and the details always map a field to
            #   a text.
            # - 'invalid_input' is for a request that matches what its route expects, and that our own code
            #   refuses.
            error_code="validation_error",
            message="The request does not match what its route expects",
            request_id=correlation_id.get(),
            details=details,
        )

        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content=error_response.model_dump(
                mode="json",
                exclude_none=True,
            ),
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(
        _: Request,
        exception: StarletteHTTPException,
    ) -> JSONResponse:
        """Handle the HTTP errors that Starlette and FastAPI raise themselves.

        They raise 'HTTPException' for an unknown route, a wrong method or a body they cannot read: always with
        a status code of 400 or more, and a sentence as detail. This handler covers nothing else, because our
        own code never raises 'HTTPException'.

        FastAPI already has a handler for it, which answers with a '{"detail": ...}' body: this one replaces it.

        It is registered on the Starlette class on purpose. The FastAPI 'HTTPException' subclasses it, so this
        handler catches both. Registered on the FastAPI class, it would miss the 404 of the router.

        Args:
            _: The HTTP request (unused, required by FastAPI).
            exception: The HTTP error raised by Starlette or FastAPI.

        Returns:
            The error response.
        """
        _log_error(
            event=HTTP_ERROR_CODE,
            status_code=exception.status_code,
            logged_fields={
                "message": exception.detail,
            },
        )

        error_response = ErrorResponse(
            error_code=HTTP_ERROR_CODE,
            message=exception.detail,
            request_id=correlation_id.get(),
        )

        return JSONResponse(
            status_code=exception.status_code,
            content=error_response.model_dump(
                mode="json",
                exclude_none=True,
            ),
            # Some of these errors come with headers, ex: 'Allow' on a wrong method
            headers=exception.headers,
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(
        _: Request,
        exception: Exception,
    ) -> JSONResponse:
        """Answer any other exception, as a safety net: it is a bug.

        The client gets a fixed sentence in production, and the type and the text of the exception in dev.

        This handler does not log the exception: the server does, ex: uvicorn. Once this handler has returned
        its response, Starlette sends it, then raises the exception again. The server catches it and logs it
        as an error, with its traceback. A log written here would be a second one for the same error.

        Raising the exception again also lets an error tracker see it.

        Args:
            _: The HTTP request (unused, required by FastAPI).
            exception: The unexpected exception.

        Returns:
            The error response.
        """
        error_response = _build_unexpected_error_response(
            exception=exception,
            is_production=is_production,
        )

        # 'CorrelationIdMiddleware' adds the request ID header to every response that goes through it. The
        # response of this handler never goes through it: 'ServerErrorMiddleware' sends that response, and it
        # sits outside 'CorrelationIdMiddleware'. So we add the header here, under the default header name of
        # 'CorrelationIdMiddleware', read from its class.
        # The header matters most for this response: a crash is the error a user is most likely to report,
        # and a gateway can only match its access log with our logs through this header.
        # No header when there is no request ID, ex: in a service without 'CorrelationIdMiddleware'.
        request_id = correlation_id.get()

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=error_response.model_dump(
                mode="json",
                exclude_none=True,
            ),
            headers=(
                {
                    CorrelationIdMiddleware.header_name: request_id,
                }
                if request_id
                else {}
            ),
        )
