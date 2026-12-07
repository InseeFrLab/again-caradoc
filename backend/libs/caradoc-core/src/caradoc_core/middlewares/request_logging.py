"""Request logging middleware for the FastAPI services."""

import time

import structlog
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from caradoc_core.utils.time import calculate_duration_in_milliseconds

logger = structlog.stdlib.get_logger(__name__)


class RequestLoggingMiddleware:
    """Log each HTTP request, and add its context to every log written while it is handled.

    uvicorn already writes one line per request: its access log. This middleware replaces it. Our logging
    configuration turns the access log off, so that a request is not logged twice.

    It is a pure ASGI middleware, not a 'BaseHTTPMiddleware' subclass, for two reasons:
    - The line logged at the end carries what an async route function or dependency bound to the log
      context, ex: a project ID. The log context belongs to an asyncio task: one piece of work run by the
      event loop, here the handling of one request. A pure ASGI middleware runs in the same task as the
      route function, so both share one log context. 'BaseHTTPMiddleware' starts a new task for everything
      that comes after it, the route function included. A new task gets a copy of the log context, so what
      the route function binds there never reaches the middleware.
    - The duration of a streamed response covers the stream. A pure ASGI middleware gets control back once
      the whole response is sent. 'BaseHTTPMiddleware' gets control back as soon as the response starts,
      before the stream: the duration it measures stops there.

    'CorrelationIdMiddleware' must wrap this middleware, so that the request ID exists when the first line
    is logged. FastAPI wraps the middlewares in the reverse order of the 'add_middleware' calls: add this
    one first, 'CorrelationIdMiddleware' after it.

    Attributes:
        app: The rest of our application, which this middleware wraps: the exception handlers, then the
            routes.
        access_log_excluded_path_prefixes: A request is not logged when its path starts with one of these
            prefixes. They are for requests that come often and tell us nothing, ex:
            - "/health": the health checks
            - "/favicon": the icon a browser asks for
            - "/.well-known/appspecific/com.chrome.devtools.json": a file the developer tools of Chrome
              ask for
    """

    def __init__(
        self,
        app: ASGIApp,
        access_log_excluded_path_prefixes: tuple[str, ...],
    ) -> None:
        """Initialize the middleware.

        Args:
            app: The rest of our application, which this middleware wraps.
            access_log_excluded_path_prefixes: Path prefixes of the requests to leave out of the access log.
        """
        self.app = app
        self.access_log_excluded_path_prefixes = access_log_excluded_path_prefixes

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ) -> None:
        """Pass one ASGI call on to 'app', and log it when it is an HTTP request.

        Args:
            scope: The description of the call: its type and, for a request, its path and its method.
            receive: The function 'app' calls to read the request body.
            send: The function 'app' calls to send the response.

        Raises:
            Exception: An error raised in 'app' goes through untouched, once the request is logged.
        """
        # Only HTTP requests are logged. Any other call goes through untouched,
        # ex: the 'lifespan' call, which starts and stops the application.
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        # We clear the log context first, so that no value bound during an earlier request leaks into
        # this one
        structlog.contextvars.clear_contextvars()

        # We skip the excluded paths, to reduce noise
        # 'path' does not hold the query string, so no query parameter value ends up in the logs
        path = scope["path"]
        if path.startswith(self.access_log_excluded_path_prefixes):
            await self.app(scope, receive, send)
            return

        # We bind the request context: every log written while this request is handled carries it.
        # The request ID is not bound here: 'add_request_id_processor' adds it to every log.
        structlog.contextvars.bind_contextvars(
            path=path,
            method=scope["method"],
        )

        start_time = time.perf_counter()

        logger.debug("request_started")

        # 'app' does not return the status code: it sends it, in the first message of the response.
        # So we give 'app' our own function in place of 'send', to read the status code on its way out.
        # 'status_code' is a local variable, not an attribute: one middleware instance serves all the
        # requests.
        status_code: int | None = None

        async def send_and_record_status_code(message: Message) -> None:
            """Record the status code when the response starts, then send the message."""
            # 'nonlocal' makes the assignment below write to the 'status_code' of '__call__'. Without it,
            # the assignment would create a new variable, local to this function.
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = message["status"]
            await send(message)

        try:
            # This call lasts for the whole request. 'app' returns nothing: it sends the response by
            # calling our function, once per message: the status and headers first, then the body, in
            # several messages for a stream. The call only ends once the last message is sent.
            await self.app(scope, receive, send_and_record_status_code)
        except Exception:
            # An error that no exception handler caught goes through here, on its way to Starlette's
            # outermost error middleware. When no response has started, that middleware answers 500
            # after us, so 500 is the status code we log.
            # We do not log the error itself: that middleware raises it again, up to the server, which logs it.
            if status_code is None:
                status_code = 500
            raise
        finally:
            # We get here once the whole response is sent: for a streamed response, the duration covers
            # the stream.
            logger.info(
                "request_processed",
                status_code=status_code,
                duration_ms=calculate_duration_in_milliseconds(start_time),
            )
