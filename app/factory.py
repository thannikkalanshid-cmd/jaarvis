"""FastAPI application factory."""

from fastapi import FastAPI

from api.routes.health import router as health_router
from core.config import Settings


def create_application(settings: Settings) -> FastAPI:
    """Create the HTTP application from injected runtime settings."""
    application = FastAPI(
        title=settings.app_name,
        debug=settings.debug,
        version="0.1.0",
    )
    application.state.settings = settings
    application.include_router(health_router)
    return application

