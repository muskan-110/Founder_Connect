"""Personalized cold-email generation tests."""

from types import SimpleNamespace

import httpx
from pydantic import ValidationError

from app.services.email_generation_service import EmailGenerationService, StructuredEmail, render_email


def profile(**overrides):
    values = {
        "full_name": "Jane Doe",
        "email": "jane@example.com",
        "education": "Computer Science",
        "university": "IIT Delhi",
        "skills": ["Python", "AI"],
        "interests": ["Developer Tools"],
        "projects": [{"name": "AI Platform", "description": "Built an AI platform", "technologies": ["Python"]}],
        "experience": [{"description": "Built Python services"}],
        "career_goal": "Join an AI startup",
        "resume_text": "Python AI developer",
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def startup(**overrides):
    values = {
        "name": "Example AI",
        "description": "AI developer tools",
        "industry": "AI infrastructure",
        "location": "Bangalore",
        "stage": "Seed",
        "tech_stack": ["Python", "AI"],
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def founder(**overrides):
    values = {"full_name": "Arjun Mehta", "bio": "AI founder", "location": "Bangalore"}
    values.update(overrides)
    return SimpleNamespace(**values)


def relationship(**overrides):
    values = {"designation": "Co-founder and CEO"}
    values.update(overrides)
    return SimpleNamespace(**values)


def test_fallback_generates_professional_draft() -> None:
    draft, provider = EmailGenerationService().generate(
        profile(),
        founder(),
        startup(),
        relationship(),
    )
    body = render_email(draft)
    assert draft.subject
    assert "Example AI" in body
    assert "Arjun" in body
    assert provider in {"openrouter", "deterministic_fallback"}


def test_missing_profile_evidence_uses_general_intro() -> None:
    draft, _ = EmailGenerationService().generate(
        profile(full_name=None, skills=[], interests=[], education=None, university=None, projects=[], experience=[], career_goal=None, resume_text=None),
        founder(),
        startup(),
        relationship(),
    )
    body = render_email(draft)
    assert "relevant experience" in body.lower() or "Opportunity" in body or "conversation" in body


def test_structured_email_rejects_missing_required_content() -> None:
    try:
        StructuredEmail(
            subject="",
            opening="",
            reason="",
            user_intro="",
            project_or_experience="",
            request="",
            closing="",
        )
    except Exception:
        return
    raise AssertionError("invalid structured email must be rejected")


def test_fallback_does_not_invent_specific_project() -> None:
    draft, _ = EmailGenerationService().generate(
        profile(projects=[], skills=[], resume_text=None),
        founder(),
        startup(),
        relationship(),
    )
    body = render_email(draft)
    assert "My relevant project" not in body


def test_invalid_provider_response_is_rejected_by_schema() -> None:
    try:
        StructuredEmail.model_validate_json('{"subject": "Hello"}')
    except ValidationError:
        return
    raise AssertionError("invalid AI response must fail structured validation")


def test_missing_founder_name_returns_general_fallback() -> None:
    draft, _ = EmailGenerationService().generate(
        profile(full_name=None, skills=[], projects=[]),
        founder(full_name="Founder"),
        startup(),
        relationship(),
    )
    assert draft.opening
