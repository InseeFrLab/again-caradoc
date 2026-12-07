"""Core application settings."""

from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings

from caradoc_core.types.log_level import LogLevel


class CoreSettings(BaseSettings):
    """Core application settings."""

    env: Literal["development", "production"] = Field(
        validation_alias="ENV",
        default="production",
    )

    log_level: LogLevel = Field(
        validation_alias="LOG_LEVEL",
        default="INFO",
    )

    # Paths to exclude from access logs.
    # A tuple because str.startswith only accepts a string or a tuple, a list raises a TypeError.
    access_log_excluded_path_prefixes: tuple[str, ...] = Field(
        validation_alias="ACCESS_LOG_EXCLUDED_PATH_PREFIXES",
        default=(),
    )

    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.env == "development"

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return not self.is_development
