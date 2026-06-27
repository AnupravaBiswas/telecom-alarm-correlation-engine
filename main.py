"""Application entry point for the Telecom Alarm RCA Engine."""

from __future__ import annotations

import logging

from src.utils import configure_logging


logger = logging.getLogger(__name__)


def main() -> None:
    """Run the application shell."""
    configure_logging()
    logger.info("Telecom Alarm RCA Engine skeleton started.")


if __name__ == "__main__":
    main()
