"""Schema of the health route."""

from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """The body of the health response.

    Attributes:
        status: Always "ok": a service that is down does not answer at all.
    """

    status: Literal["ok"]
