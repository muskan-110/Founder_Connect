"""Validation and processing utilities."""
"""Startup stage and category classification guards."""


EXCLUDED_COMPANY_CATEGORIES = {
    "publicly_listed",
    "large_established_corporation",
    "mature_business",
}

ALLOWED_STARTUP_STAGES = {
    "pre_seed",
    "seed",
    "series_a",
    "series_b",
    "needs_review",
}


def classify_stage(stage: str | None) -> str:
    if stage in ALLOWED_STARTUP_STAGES:
        return stage
    return "needs_review"


def is_primary_startup_candidate(
    *,
    category: str,
    publicly_listed: bool,
    established_corporation: bool,
    operating_evidence_url: str | None,
) -> bool:
    if category in EXCLUDED_COMPANY_CATEGORIES:
        return False
    if publicly_listed or established_corporation:
        return False
    return bool(operating_evidence_url)
