"""Startup API schema and normalization tests."""

from fastapi.testclient import TestClient

from app.main import app
from app.routes.startups import normalize_domain
from app.schemas.startup import StartupCreate

client = TestClient(app)


def test_startup_domain_normalization() -> None:
    assert normalize_domain("https://www.Example.com/careers") == "example.com"
    assert normalize_domain("  ") is None


def test_startup_create_rejects_empty_name() -> None:
    try:
        StartupCreate(name=" ")
    except ValueError:
        return
    raise AssertionError("empty startup names must be rejected")


def test_startup_list_route_is_public() -> None:
    response = client.get("/api/startups?page=1&page_size=20")
    assert response.status_code in (200, 503)
