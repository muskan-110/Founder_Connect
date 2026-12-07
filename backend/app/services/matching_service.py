"""Explainable, lightweight founder matching logic."""

import math
import re
from collections import Counter

from ..config import get_settings


TOKEN_PATTERN = re.compile(r"[a-z0-9+#.]+")


def normalize_terms(values: list[str] | None) -> set[str]:
    terms = set()
    for value in values or []:
        for token in TOKEN_PATTERN.findall(value.lower()):
            if len(token) >= 2:
                terms.add(token)
    return terms


def text_vector(text: str) -> Counter:
    return Counter(TOKEN_PATTERN.findall(text.lower()))


def cosine_similarity(left: str, right: str) -> float:
    left_vector = text_vector(left)
    right_vector = text_vector(right)
    if not left_vector or not right_vector:
        return 0.0
    dot = sum(left_vector[token] * right_vector[token] for token in left_vector.keys() & right_vector.keys())
    left_norm = math.sqrt(sum(value * value for value in left_vector.values()))
    right_norm = math.sqrt(sum(value * value for value in right_vector.values()))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return dot / (left_norm * right_norm)


def overlap(left: set[str], right: set[str]) -> list[str]:
    return sorted(left & right)


def profile_text(profile) -> str:
    parts = [
        profile.education,
        profile.career_goal,
        profile.resume_text,
        profile.university,
    ]
    if isinstance(profile.projects, list):
        parts.extend(
            str(value)
            for project in profile.projects
            for value in (
                project.get("name") if isinstance(project, dict) else None,
                project.get("description") if isinstance(project, dict) else None,
                " ".join(project.get("technologies", [])) if isinstance(project, dict) else None,
            )
            if value
        )
    if isinstance(profile.experience, list):
        parts.extend(str(value) for value in profile.experience)
    return " ".join(str(part) for part in parts if part)


def company_text(startup) -> str:
    return " ".join(str(value) for value in (
        startup.name,
        startup.description,
        startup.industry,
        startup.location,
        startup.stage,
        startup.tech_stack,
    ) if value)


def score_match(profile, startup, founder) -> dict:
    settings = get_settings()
    profile_skills = normalize_terms(profile.skills)
    profile_interests = normalize_terms(profile.interests)
    startup_terms = normalize_terms(
        list(startup.tech_stack or [])
        + [startup.industry or "", startup.description or "", startup.stage or ""]
    )
    founder_terms = normalize_terms([founder.full_name, founder.bio or "", founder.location or ""])

    shared_skills = overlap(profile_skills, startup_terms)
    shared_interests = overlap(profile_interests, startup_terms)
    education_terms = normalize_terms([profile.education or "", profile.university or ""])
    company_education_terms = normalize_terms([startup.description or "", startup.industry or "", startup.location or ""])
    shared_education = overlap(education_terms, company_education_terms)

    experience_text = profile_text(profile)
    shared_experience = []
    for project in profile.projects or []:
        if isinstance(project, dict):
            text = f"{project.get('name', '')} {project.get('description', '')}".strip()
            if text and cosine_similarity(text, company_text(startup)) > 0:
                shared_experience.append(text[:120])

    skill_score = len(shared_skills) / max(len(profile_skills), 1)
    interest_score = len(shared_interests) / max(len(profile_interests), 1)
    education_score = len(shared_education) / max(len(education_terms), 1)
    experience_score = 1.0 if shared_experience else 0.0
    text_score = cosine_similarity(experience_text, company_text(startup))

    weighted = (
        skill_score * settings.match_skill_weight
        + interest_score * settings.match_industry_weight
        + education_score * settings.match_education_weight
        + experience_score * settings.match_experience_weight
        + text_score * settings.match_text_weight
    )
    evidence_count = sum(bool(values) for values in (
        shared_skills,
        shared_interests,
        shared_education,
        shared_experience,
        text_score > 0,
    ))
    if evidence_count == 0:
        weighted = 0.0
    match_score = round(max(0.0, min(weighted * 100.0, 100.0)), 2)

    explanation_parts = []
    if shared_skills:
        explanation_parts.append(f"shared skills: {', '.join(shared_skills[:5])}")
    if shared_interests:
        explanation_parts.append(f"shared interests: {', '.join(shared_interests[:5])}")
    if shared_education:
        explanation_parts.append("education or university relevance")
    if shared_experience:
        explanation_parts.append("project or experience relevance")
    if text_score > 0:
        explanation_parts.append("textual profile and company relevance")
    explanation = (
        "Recommended based on " + "; ".join(explanation_parts)
        if explanation_parts
        else "Insufficient profile evidence to establish a strong match"
    )

    return {
        "match_score": match_score,
        "shared_skills": shared_skills,
        "shared_interests": shared_interests,
        "shared_education": shared_education,
        "shared_experience": shared_experience,
        "explanation": explanation,
    }
