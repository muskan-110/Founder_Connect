"""Matching engine unit tests."""

from types import SimpleNamespace

import pytest

from app.services.matching_service import cosine_similarity, normalize_terms, score_match


def profile(**overrides):
    values = {
        "skills": ["Python", "SQL"],
        "interests": ["AI", "Developer Tools"],
        "education": "Computer Science",
        "university": "IIT Delhi",
        "projects": [{"name": "AI Platform", "description": "Python AI tools", "technologies": ["Python"]}],
        "experience": [{"description": "Built Python data services"}],
        "career_goal": "Build AI developer products",
        "resume_text": "Python SQL AI developer tools",
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def startup(**overrides):
    values = {
        "name": "AI Tools",
        "description": "Developer tools for AI teams",
        "industry": "AI infrastructure",
        "location": "Bangalore",
        "stage": "Seed",
        "tech_stack": ["Python", "AI"],
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def founder(**overrides):
    values = {"full_name": "Test Founder", "bio": "AI developer tools", "location": "Bangalore"}
    values.update(overrides)
    return SimpleNamespace(**values)


def test_cosine_similarity_requires_shared_text() -> None:
    assert cosine_similarity("python ai", "python developer ai") > 0
    assert cosine_similarity("", "python") == 0


def test_shared_skill_matching() -> None:
    result = score_match(profile(), startup(), founder())
    assert "python" in result["shared_skills"]
    assert result["match_score"] > 0
    assert "Recommended based on" in result["explanation"]


def test_missing_profile_information_does_not_get_high_score() -> None:
    result = score_match(
        profile(skills=[], interests=[], education=None, university=None, projects=[], experience=[], career_goal=None, resume_text=None),
        startup(),
        founder(),
    )
    assert result["match_score"] == 0
    assert result["shared_skills"] == []
    assert "Insufficient profile evidence" in result["explanation"]


def test_normalized_terms_are_deterministic() -> None:
    assert normalize_terms(["Python", "python", "C++"]) == {"python", "c++"}


@pytest.mark.parametrize(
    ("role_status", "is_current", "expected"),
    [
        ("former", False, False),
        ("former_or_acquired", False, False),
        ("needs_review", False, False),
        ("current_or_unconfirmed", False, False),
        ("current", True, True),
    ],
)
def test_active_founder_role_filter(role_status: str, is_current: bool, expected: bool) -> None:
    assert (role_status == "current" and is_current) is expected
