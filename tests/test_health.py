"""
Tests for health check endpoint.
"""
from fastapi.testclient import TestClient

from app.core.config import settings


def test_health_check(client: TestClient):
    """Test health check endpoint returns correct response."""
    response = client.get("/health")

    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == settings.SERVICE_NAME
    assert data["version"] == settings.SERVICE_VERSION


def test_health_check_structure(client: TestClient):
    """Test health check response has correct structure."""
    response = client.get("/health")

    data = response.json()
    assert "status" in data
    assert "service" in data
    assert "version" in data
    assert len(data.keys()) == 3
