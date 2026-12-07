"""Authentication dependency tests."""

from fastapi.testclient import TestClient
from fastapi import HTTPException

from app.main import app
from app.security.authentication import verify_supabase_token

client = TestClient(app)


def test_missing_token_is_rejected() -> None:
    try:
        verify_supabase_token(None)
    except HTTPException as exc:
        assert exc.status_code == 401
    else:
        raise AssertionError("missing token must be rejected")


def test_profile_route_requires_authentication() -> None:
    response = client.get("/api/profiles/me")
    assert response.status_code == 401


def test_outreach_route_requires_authentication() -> None:
    response = client.get("/api/outreach")
    assert response.status_code == 401


def test_resume_upload_requires_authentication() -> None:
    response = client.post(
        "/api/profiles/resume/upload",
        files={"resume": ("resume.pdf", b"%PDF-invalid", "application/pdf")},
    )
    assert response.status_code == 401


def test_matching_route_requires_authentication() -> None:
    response = client.get("/api/matching/founders")
    assert response.status_code == 401
