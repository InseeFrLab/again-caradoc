"""Schemas of the routes that start a job."""

from uuid import UUID

from pydantic import BaseModel


class JobStartedResponse(BaseModel):
    """The body of the answer when a job starts.

    Attributes:
        job_id: The ID of the job that starts.
    """

    job_id: UUID
