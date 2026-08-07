"""Jarvis application entry point."""

import logging

import uvicorn

from app.factory import create_application
from core.config import get_settings
from core.logging import configure_logging


def main() -> None:
    """Configure infrastructure and run the local HTTP service."""
    settings = get_settings()
    configure_logging(settings)
    logging.getLogger(__name__).info(
        "Starting %s in %s mode", settings.app_name, settings.environment
    )
    uvicorn.run(
        create_application(settings),
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    main()
