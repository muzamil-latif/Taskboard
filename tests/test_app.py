"""Tests that run in CI. They need no database."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import app  # noqa: E402


def client():
    app.config["TESTING"] = True
    return app.test_client()


def test_health_returns_ok():
    response = client().get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_version_endpoint():
    response = client().get("/api/version")
    assert response.status_code == 200
    assert "version" in response.get_json()


def test_create_task_requires_title():
    response = client().post("/api/tasks", json={"title": "   "})
    assert response.status_code == 400


def test_metrics_endpoint_exposes_prometheus_format():
    client().get("/health")
    response = client().get("/metrics")
    assert response.status_code == 200
    assert b"http_requests_total" in response.data
