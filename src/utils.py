"""Shared utility helpers for the Telecom Alarm RCA project."""

from __future__ import annotations

import logging
from pathlib import Path


LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def configure_logging(level: int = logging.INFO) -> None:
    """Configure application logging."""
    logging.basicConfig(level=level, format=LOG_FORMAT)


def project_root() -> Path:
    """Return the project root directory."""
    return Path(__file__).resolve().parents[1]
