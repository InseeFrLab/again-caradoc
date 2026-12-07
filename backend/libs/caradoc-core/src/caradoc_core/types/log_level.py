"""Convenience LogLevel type."""

from typing import Literal

type LogLevel = Literal[
    "DEBUG",
    "INFO",
    "WARNING",
    "ERROR",
    "CRITICAL",
]
