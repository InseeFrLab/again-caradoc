"""Errors that an API returns to its client.

Only the error classes are re-exported. 'register_exception_handlers' stays in 'exception_handlers',
because importing it loads FastAPI, which code that only raises a 'CaradocError' has no reason to load.
"""

from caradoc_core.exceptions.exceptions import (
    AuthenticationError,
    AuthorizationError,
    CaradocError,
    ConflictError,
    InvalidInputError,
    ResourceNotFoundError,
    ServiceUnavailableError,
)

__all__ = [
    "AuthenticationError",
    "AuthorizationError",
    "CaradocError",
    "ConflictError",
    "InvalidInputError",
    "ResourceNotFoundError",
    "ServiceUnavailableError",
]
