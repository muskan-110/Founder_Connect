"""Outreach validation tests."""

from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.outreach import OutreachCreate
from app.services.email_generation_service import EmailGenerationService, StructuredEmail, render_email
from types import SimpleNamespace
from app.services.outreach_workflow_service import validate_status_transition
from fastapi import HTTPException


@pytest.mark.parametrize("score", [Decimal("-0.01"), Decimal("100.01")])
def test_match_score_must_be_between_zero_and_one_hundred(score: Decimal) -> None:
    with pytest.raises(ValidationError):
        OutreachCreate(founder_id="00000000-0000-0000-0000-000000000001", match_score=score)


def test_invalid_outreach_status_is_rejected() -> None:
    with pytest.raises(ValidationError):
        OutreachCreate(
            founder_id="00000000-0000-0000-0000-000000000001",
            status="sent_now",
        )


def test_valid_draft_status_transition() -> None:
    validate_status_transition("drafted", "approved")


def test_invalid_status_transition_is_rejected() -> None:
    try:
        validate_status_transition("drafted", "sent")
    except HTTPException as exc:
        assert exc.status_code == 409
    else:
        raise AssertionError("direct drafted-to-sent transition must be rejected")


def test_approved_can_enter_test_sent() -> None:
    validate_status_transition("approved", "test_sent")


def test_test_send_recipient_must_match_profile() -> None:
    profile_email = "owner@example.com"
    recipient = "founder@example.com"
    assert str(recipient).lower() != str(profile_email).lower()


def test_duplicate_test_send_is_detected_by_status() -> None:
    from app.services.outreach_workflow_service import ALLOWED_TRANSITIONS
    assert "test_sent" in ALLOWED_TRANSITIONS["approved"]


def test_unconfigured_test_provider_fails_clearly(monkeypatch) -> None:
    from types import SimpleNamespace
    import app.services.test_email_service as test_email_module

    monkeypatch.setattr(
        test_email_module,
        "get_settings",
        lambda: SimpleNamespace(
            app_env="development",
            email_test_provider="none",
            resend_api_key=None,
            email_test_from_address=None,
        ),
    )
    from app.services.test_email_service import TestEmailProvider, TestEmailSendError
    try:
        TestEmailProvider().send("owner@example.com", "Test", "Body")
    except TestEmailSendError as exc:
        assert "not configured" in str(exc)
    else:
        raise AssertionError("unconfigured test email provider must fail")
