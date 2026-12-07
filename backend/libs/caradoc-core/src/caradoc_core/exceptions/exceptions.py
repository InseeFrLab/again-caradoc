"""Errors that an API returns to its client.

Two levels:
- Families, declared here, one per HTTP status. Each sets the status code, a generic error code and a
  default message.
- Conditions, declared in the package that owns them, ex: 'control_api.exceptions'. A condition subclasses a
  family and sets its own 'error_code' and 'message'. The client branches on the error code, so a case the
  client must react to gets its own class, never a code passed where the error is raised.
"""

from collections.abc import Mapping
from types import MappingProxyType
from typing import Any


class CaradocError(Exception):
    """Base class of every error that an API returns on purpose.

    Only the APIs raise it, because it carries an HTTP status. Code that a worker also runs must not raise it:
    inside a Temporal activity, it would count as a bug and be retried.

    Attributes:
        status_code: The HTTP status code of the response.
        error_code: The identifier the client branches on. It is also the name of the log event.
        message: A sentence in English, for developers. The class default is used unless the raise site gives
            another one. A front-end never shows it: it maps the error code to a sentence of its own.
        headers: The HTTP headers sent with the error response.
        details: Public data for the client, ex: field errors, limits, retry hints.
        context: Private data, logged and never sent to the client.
    """

    status_code: int = 500
    error_code: str = "internal_error"
    message: str = "An unexpected error occurred"
    # A read-only mapping: a class attribute is shared by every instance, so it must never be modified in place
    headers: Mapping[str, str] = MappingProxyType({})

    def __init__(
        self,
        message: str | None = None,
        details: dict[str, Any] | None = None,
        **context: object,
    ) -> None:
        """Initialize the error.

        Args:
            message: A sentence for developers, when the class default does not fit.
            details: Public data for the client.
            **context: Private data, logged and never sent to the client, ex: job_id=job_id.
        """
        # The instance attribute hides the class default only when the raise site gives a message
        self.message = message or self.message
        self.details = details
        self.context = context
        super().__init__(self.message)


class AuthenticationError(CaradocError):
    status_code = 401
    error_code = "authentication_failed"
    message = "Authentication failed"
    # HTTP requires every 401 to name the authentication scheme the client should use (RFC 9110), and the bearer
    # token standard (RFC 6750) names it "Bearer"
    headers = MappingProxyType(
        {
            "WWW-Authenticate": "Bearer",
        }
    )


class AuthorizationError(CaradocError):
    status_code = 403
    error_code = "permission_denied"
    message = "Permission denied"


class ResourceNotFoundError(CaradocError):
    status_code = 404
    error_code = "not_found"
    message = "Resource not found"


class ConflictError(CaradocError):
    status_code = 409
    error_code = "conflict"
    message = "The request conflicts with the current state"


class InvalidInputError(CaradocError):
    status_code = 422
    error_code = "invalid_input"
    message = "Invalid input"


class ServiceUnavailableError(CaradocError):
    status_code = 503
    error_code = "service_unavailable"
    message = "Service temporarily unavailable"
