"""Transform manually researched startup, founder and contact data
into FounderConnect's reviewable import format.

Important:
- Research records are never automatically approved.
- Explicit reviewed exclusions are always preserved.
- Original research statuses are retained separately from normalized fields.
"""

from copy import deepcopy
from typing import Any


def _clean(value: Any) -> str | None:
    if value is None:
        return None
    value = str(value).strip()
    return value or None


def _normalise_status(value: Any, default: str = "needs_review") -> str:
    return (_clean(value) or default).lower().replace(" ", "_")


def _approval_status(_: dict) -> str:
    # Human approval is always required.
    return "needs_review"


def _source_list(item: dict) -> list[dict]:
    sources = item.get("sources") or []

    if not isinstance(sources, list):
        return []

    result = []
    for source in sources:
        if not isinstance(source, dict):
            continue

        source_url = _clean(source.get("source_url"))
        if not source_url:
            continue

        result.append({
            "source_url": source_url,
            "source_type": _clean(
                source.get("source_type")
                or source.get("source_name")
            ) or "Public source",
            "information_found": _clean(
                source.get("information_found")
                or source.get("evidence_snippet")
            ) or "",
        })

    return result


def transform_startup(item: dict) -> dict:
    """Convert one researched startup while preserving research decisions."""

    raw_operating_status = _normalise_status(
        item.get("research_operating_status")
        or item.get("operating_status")
    )

    raw_india_status = _normalise_status(
        item.get("research_india_origin_status")
        or item.get("india_origin_status")
    )

    original_disposition = _normalise_status(
        item.get("research_disposition"),
        default="needs_review",
    )

    excluded = (
        original_disposition == "reviewed_excluded"
        or raw_operating_status == "acquired"
        or raw_india_status == "not_indian_origin"
    )

    research_disposition = (
        "reviewed_excluded" if excluded else original_disposition
    )

    operating_status = (
        "acquired"
        if raw_operating_status == "acquired"
        else (
            "confirmed_operating"
            if raw_operating_status == "confirmed_operating"
            else "needs_review"
        )
    )

    india_origin_status = (
        "confirmed"
        if raw_india_status == "confirmed"
        else "not_confirmed"
    )

    return {
        "name": _clean(item.get("name")),
        "website": _clean(item.get("website")),
        "domain": _clean(item.get("domain")),
        "description": _clean(item.get("description")),
        "industry": _clean(item.get("industry")),
        "location": _clean(item.get("location")),
        "stage": _clean(item.get("stage")),
        "startup_stage": _normalise_status(item.get("startup_stage")),
        "company_category": _normalise_status(item.get("company_category")),
        "tech_stack": item.get("tech_stack"),
        "careers_url": _clean(item.get("careers_url")),
        "source_url": _clean(item.get("source_url")),
        "sources": _source_list(item),

        "operating_status": operating_status,
        "india_origin_status": india_origin_status,
        "country_origin": _clean(item.get("country_origin")),
        "founding_year": item.get("founding_year"),
        "latest_funding_stage": _clean(item.get("latest_funding_stage")),

        "company_identity_confidence": item.get("company_identity_confidence"),
        "operating_status_confidence": item.get("operating_status_confidence"),
        "startup_stage_confidence": item.get("startup_stage_confidence"),
        "founder_identity_confidence": item.get("founder_identity_confidence"),
        "contact_evidence_confidence": item.get("contact_evidence_confidence"),

        "research_operating_status": raw_operating_status,
        "research_india_origin_status": raw_india_status,
        "research_disposition": research_disposition,
        "research_stage": _normalise_status(
            item.get("research_stage") or item.get("startup_stage")
        ),
        "research_category": _normalise_status(
            item.get("research_category") or item.get("company_category")
        ),
        "research_summary": _clean(item.get("research_summary")),

        "approval_status": _approval_status(item),
    }


def transform_founder(item: dict) -> dict:
    """Convert one founder record into the import format."""

    role_status = _normalise_status(
        item.get("role_status")
        or item.get("status")
    )

    is_current = (
        role_status == "current"
        and item.get("is_current", True) is True
    )

    return {
        "startup_name": _clean(item.get("startup_name")),
        "full_name": _clean(
            item.get("full_name")
            or item.get("name")
        ),
        "designation": _clean(
            item.get("designation")
            or item.get("role")
        ),
        "role_status": role_status,
        "is_current": is_current,
        "linkedin_url": _clean(item.get("linkedin_url")),
        "bio": _clean(item.get("bio")),
        "location": _clean(item.get("location")),
        "source_url": _clean(item.get("source_url")),
        "evidence_snippet": _clean(
            item.get("evidence_snippet")
            or item.get("verification_evidence")
        ),
        "sources": _source_list(item),
        "approval_status": _approval_status(item),
        "confidence_score": item.get("confidence_score"),
    }


def transform_contact(item: dict) -> dict:
    """Convert one founder contact without upgrading its verification status."""

    verification_status = _normalise_status(
        item.get("verification_status"),
        default="unknown",
    )

    allowed_statuses = {"verified", "unverified", "invalid", "unknown"}
    if verification_status not in allowed_statuses:
        verification_status = "unknown"

    return {
        "startup_name": _clean(item.get("startup_name")),
        "founder_name": _clean(
            item.get("founder_name")
            or item.get("full_name")
        ),
        "email": (
            _clean(item.get("email")).lower()
            if _clean(item.get("email"))
            else None
        ),
        "email_type": _clean(item.get("email_type")),
        "source_name": _clean(item.get("source_name")),
        "verification_status": verification_status,
        "verification_method": _clean(
            item.get("verification_method")
        ),
        "verified_at": item.get("verified_at"),
        "source_url": _clean(item.get("source_url")),
        "verification_evidence": _clean(
            item.get("verification_evidence")
        ),
        "sources": _source_list(item),
        "approval_status": _approval_status(item),
        "confidence_score": item.get("confidence_score"),
    }


def _dedupe(items: list[dict], key_fields: tuple[str, ...]) -> list[dict]:
    """Merge duplicate records while preserving non-empty information."""

    result = []
    positions = {}

    for item in items:
        key = tuple(
            (_clean(item.get(field)) or "").casefold()
            for field in key_fields
        )

        if not any(key):
            continue

        if key not in positions:
            positions[key] = len(result)
            result.append(deepcopy(item))
            continue

        existing = result[positions[key]]

        for field, value in item.items():
            if value is None or value == "" or value == []:
                continue

            if existing.get(field) is None or existing.get(field) == "" or existing.get(field) == []:
                existing[field] = deepcopy(value)
            elif field.startswith("research_"):
                # New research decisions should take precedence.
                existing[field] = deepcopy(value)

    return result


def merge_researched_dataset(
    existing_records: dict,
    researched_data: dict,
) -> dict:
    """Merge researched records into the existing pipeline dataset.

    Existing records are retained. New researched records are added in
    needs_review status and must be explicitly approved by a human.
    """

    merged = deepcopy(existing_records or {})

    merged.setdefault("startups", [])
    merged.setdefault("founders", [])
    merged.setdefault("contacts", [])
    merged.setdefault("dataset_notes", [])

    researched_startups = researched_data.get("startups") or []
    researched_founders = researched_data.get("founders") or []
    researched_contacts = researched_data.get("contacts") or []

    transformed_startups = [
        transform_startup(item)
        for item in researched_startups
        if isinstance(item, dict) and _clean(item.get("name"))
    ]

    transformed_founders = [
        transform_founder(item)
        for item in researched_founders
        if isinstance(item, dict)
        and _clean(item.get("startup_name"))
        and _clean(item.get("full_name") or item.get("name"))
    ]

    # Some research files store founders inside each startup record.
    # Include those too, without duplicating top-level founder entries.
    for startup in researched_startups:
        if not isinstance(startup, dict):
            continue

        startup_name = _clean(startup.get("name"))
        for founder in startup.get("founders") or []:
            if not isinstance(founder, dict):
                continue

            transformed = transform_founder({
                **founder,
                "startup_name": startup_name,
            })
            if transformed.get("full_name"):
                transformed_founders.append(transformed)

    transformed_contacts = [
        transform_contact(item)
        for item in researched_contacts
        if isinstance(item, dict)
        and _clean(item.get("startup_name"))
        and _clean(item.get("founder_name") or item.get("full_name"))
        and _clean(item.get("email"))
    ]

    merged["startups"] = _dedupe(
        merged["startups"] + transformed_startups,
        ("domain", "name"),
    )

    merged["founders"] = _dedupe(
        merged["founders"] + transformed_founders,
        ("startup_name", "full_name"),
    )

    merged["contacts"] = _dedupe(
        merged["contacts"] + transformed_contacts,
        ("startup_name", "founder_name", "email"),
    )

    notes = researched_data.get("dataset_notes") or []
    if isinstance(notes, list):
        for note in notes:
            note = _clean(note)
            if note and note not in merged["dataset_notes"]:
                merged["dataset_notes"].append(note)

    merged["dataset_notes"].append(
        "Researched records were added with approval_status=needs_review. "
        "Explicit exclusions are preserved. Human approval is required "
        "before database import."
    )

    return merged