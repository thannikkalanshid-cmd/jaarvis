"""Tests for foundational operational endpoints."""

from fastapi.testclient import TestClient

from app.factory import create_application
from core.config import Settings


def test_health_check_reports_service_availability() -> None:
    """The health endpoint exposes a stable availability contract."""
    application = create_application(Settings(environment="test", log_dir="logs"))

    with TestClient(application) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
