"""Error response model, shared by every API."""

from typing import Any

from pydantic import BaseModel


class ErrorResponse(BaseModel):
    """The body of every error response.

    Attributes:
        error_code: The identifier the client branches on, ex: "job_already_running".
        message: A sentence in English, for developers. A front-end never shows it: it maps the error code to a
            sentence of its own. It can change at any time, so a client must not parse it.
        request_id: The ID of the request, to find its logs. None when the error has no request ID.
        details: Public data the client needs to show or decide, ex: field errors.
    """

    error_code: str
    message: str
    request_id: str | None
    details: dict[str, Any] | None = None
