"""Idempotent importer for explicitly approved pipeline records."""

import sys
from pathlib import Path
from uuid import uuid4

from sqlalchemy import select

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.database import SessionLocal
from app.models import Founder, FounderContact, Source, Startup, StartupFounder


def normalize_domain(value: str | None) -> str | None:
    if not value:
        return None

    value = value.strip().lower()
    value = value.replace("https://", "", 1)
    value = value.replace("http://", "", 1)

    if value.startswith("www."):
        value = value[4:]

    return value.split("/", 1)[0].split(":", 1)[0] or None


def is_active_startup(item: dict) -> bool:
    """Only allow explicitly eligible Indian startups."""

    disposition = (
        item.get("research_disposition") or "needs_review"
    ).strip().lower()

    operating_status = (
        item.get("research_operating_status")
        or item.get("operating_status")
        or "needs_review"
    ).strip().lower()

    india_status = (
        item.get("research_india_origin_status")
        or item.get("india_origin_status")
        or "needs_review"
    ).strip().lower()

    if disposition == "reviewed_excluded":
        return False

    if operating_status != "confirmed_operating":
        return False

    if india_status != "confirmed":
        return False

    if item.get("operating_status") == "acquired":
        return False

    if item.get("research_operating_status") == "acquired":
        return False

    if item.get("research_india_origin_status") == "not_indian_origin":
        return False

    return True


def is_active_founder_role(item: dict) -> bool:
    """Only allow a founder relationship explicitly marked current."""

    role_status = (
        item.get("role_status") or "needs_review"
    ).strip().lower()

    return (
        role_status == "current"
        and item.get("is_current") is True
    )


def _safe_sources(item: dict) -> list[dict]:
    sources = item.get("sources") or []

    if not isinstance(sources, list):
        return []

    return [
        source
        for source in sources
        if isinstance(source, dict) and source.get("source_url")
    ]


def ensure_contact_evidence(session, founder, contact, item: dict) -> int:
    """Create missing contact evidence rows without duplicating source URLs."""

    created = 0
    sources = _safe_sources(item)

    if not sources and item.get("source_url"):
        sources = [{
            "source_url": item["source_url"],
            "source_type": item.get("source_name"),
            "information_found": item.get("verification_evidence"),
        }]

    for source in sources:
        source_url = source.get("source_url")
        if not source_url:
            continue

        existing_source = session.scalar(
            select(Source).where(
                Source.founder_contact_id == contact.id,
                Source.source_url == source_url,
            )
        )

        if existing_source:
            continue

        session.add(Source(
            id=uuid4(),
            founder_id=founder.id,
            founder_contact_id=contact.id,
            source_url=source_url,
            source_type=(
                source.get("source_type")
                or item.get("source_name")
                or "Contact evidence"
            ),
            information_found=(
                source.get("information_found")
                or item.get("verification_evidence")
                or ""
            ),
        ))

        created += 1

    return created


def _add_startup_sources(session, startup, item: dict, report: dict) -> None:
    for source in _safe_sources(item):
        source_url = source.get("source_url")

        existing_source = session.scalar(
            select(Source).where(
                Source.startup_id == startup.id,
                Source.source_url == source_url,
            )
        )

        if existing_source:
            continue

        session.add(Source(
            id=uuid4(),
            startup_id=startup.id,
            source_url=source_url,
            source_type=source.get("source_type") or "Startup source",
            information_found=source.get("information_found") or "",
        ))

        report["sources"] += 1


def _add_founder_sources(
    session,
    startup,
    founder,
    item: dict,
    report: dict,
) -> None:
    for source in _safe_sources(item):
        source_url = source.get("source_url")

        existing_source = session.scalar(
            select(Source).where(
                Source.founder_id == founder.id,
                Source.source_url == source_url,
            )
        )

        if existing_source:
            continue

        session.add(Source(
            id=uuid4(),
            startup_id=startup.id,
            founder_id=founder.id,
            source_url=source_url,
            source_type=source.get("source_type") or "Founder source",
            information_found=source.get("information_found") or "",
        ))

        report["sources"] += 1


def import_approved(records: dict) -> dict:
    """Import only explicitly approved and eligible records.

    This function does not send emails.
    """

    report = {
        "startups": 0,
        "founders": 0,
        "relationships": 0,
        "contacts": 0,
        "sources": 0,
        "duplicates": 0,
        "skipped_startups": 0,
        "skipped_founders": 0,
        "skipped_contacts": 0,
    }

    session = SessionLocal()

    try:
        with session.begin():
            startup_by_name = {}

            # ---------------------------------------------------------
            # 1. Import approved, active, confirmed Indian startups.
            # ---------------------------------------------------------
            for item in records.get("startups", []):
                if item.get("approval_status") != "approved":
                    report["skipped_startups"] += 1
                    continue

                if not is_active_startup(item):
                    report["skipped_startups"] += 1
                    continue

                name = item.get("name")
                if not name:
                    report["skipped_startups"] += 1
                    continue

                domain = normalize_domain(item.get("domain"))

                if domain:
                    startup = session.scalar(
                        select(Startup).where(
                            Startup.domain_normalized == domain
                        )
                    )
                else:
                    startup = session.scalar(
                        select(Startup).where(
                            Startup.name.ilike(name)
                        )
                    )

                if startup:
                    report["duplicates"] += 1
                else:
                    startup = Startup(
                        id=uuid4(),
                        name=name,
                        website=item.get("website"),
                        domain=item.get("domain"),
                        domain_normalized=domain,
                        description=item.get("description"),
                        industry=item.get("industry"),
                        location=item.get("location"),
                        stage=item.get("stage"),
                        startup_stage=item.get("startup_stage"),
                        company_category=item.get("company_category"),
                        operating_status=item.get("operating_status"),
                        india_origin_status=item.get("india_origin_status"),
                        country_origin=item.get("country_origin"),
                        founding_year=item.get("founding_year"),
                        latest_funding_stage=item.get("latest_funding_stage"),
                        company_identity_confidence=item.get(
                            "company_identity_confidence"
                        ),
                        operating_status_confidence=item.get(
                            "operating_status_confidence"
                        ),
                        startup_stage_confidence=item.get(
                            "startup_stage_confidence"
                        ),
                        founder_identity_confidence=item.get(
                            "founder_identity_confidence"
                        ),
                        contact_evidence_confidence=item.get(
                            "contact_evidence_confidence"
                        ),
                        research_disposition=item.get(
                            "research_disposition"
                        ),
                        research_stage=item.get("research_stage"),
                        research_category=item.get("research_category"),
                        tech_stack=item.get("tech_stack"),
                        careers_url=item.get("careers_url"),
                        source_url=item.get("source_url"),
                    )

                    session.add(startup)
                    session.flush()
                    report["startups"] += 1

                startup_by_name[name.casefold()] = startup

                _add_startup_sources(
                    session,
                    startup,
                    item,
                    report,
                )

            # ---------------------------------------------------------
            # 2. Import only approved current founders whose startup
            #    was eligible in this import run.
            # ---------------------------------------------------------
            founder_by_key = {}

            for item in records.get("founders", []):
                if item.get("approval_status") != "approved":
                    report["skipped_founders"] += 1
                    continue

                if not is_active_founder_role(item):
                    report["skipped_founders"] += 1
                    continue

                startup_name = item.get("startup_name")
                founder_name = item.get("full_name")

                if not startup_name or not founder_name:
                    report["skipped_founders"] += 1
                    continue

                # Do not fall back to an unrelated pre-existing startup.
                startup = startup_by_name.get(startup_name.casefold())

                if not startup:
                    report["skipped_founders"] += 1
                    continue

                founder = session.scalar(
                    select(Founder)
                    .join(
                        StartupFounder,
                        StartupFounder.founder_id == Founder.id,
                    )
                    .where(
                        Founder.full_name.ilike(founder_name),
                        StartupFounder.startup_id == startup.id,
                    )
                )

                if founder:
                    report["duplicates"] += 1
                else:
                    founder = Founder(
                        id=uuid4(),
                        full_name=founder_name,
                        linkedin_url=item.get("linkedin_url"),
                        bio=item.get("bio"),
                        location=item.get("location"),
                    )

                    session.add(founder)
                    session.flush()
                    report["founders"] += 1

                founder_by_key[
                    (startup_name.casefold(), founder_name.casefold())
                ] = founder

                relationship = session.scalar(
                    select(StartupFounder).where(
                        StartupFounder.startup_id == startup.id,
                        StartupFounder.founder_id == founder.id,
                    )
                )

                if not relationship:
                    session.add(StartupFounder(
                        id=uuid4(),
                        startup_id=startup.id,
                        founder_id=founder.id,
                        designation=item.get("designation"),
                        is_current=True,
                        role_status="current",
                    ))
                    report["relationships"] += 1
                else:
                    relationship.designation = item.get(
                        "designation"
                    ) or relationship.designation
                    relationship.role_status = "current"
                    relationship.is_current = True

                _add_founder_sources(
                    session,
                    startup,
                    founder,
                    item,
                    report,
                )

            # ---------------------------------------------------------
            # 3. Import only explicitly approved, verified contacts.
            # ---------------------------------------------------------
            for item in records.get("contacts", []):
                if item.get("approval_status") != "approved":
                    report["skipped_contacts"] += 1
                    continue

                if (
                    (item.get("verification_status") or "").lower()
                    != "verified"
                ):
                    report["skipped_contacts"] += 1
                    continue

                startup_name = item.get("startup_name")
                founder_name = item.get("founder_name")
                email = (item.get("email") or "").strip().lower()

                if not startup_name or not founder_name or not email:
                    report["skipped_contacts"] += 1
                    continue

                key = (
                    startup_name.casefold(),
                    founder_name.casefold(),
                )

                founder = founder_by_key.get(key)

                # A contact is only imported if its founder was imported
                # as an approved, current founder in this same run.
                if not founder:
                    report["skipped_contacts"] += 1
                    continue

                existing = session.scalar(
                    select(FounderContact).where(
                        FounderContact.founder_id == founder.id,
                        FounderContact.email == email,
                    )
                )

                if existing:
                    report["duplicates"] += 1

                    # Never downgrade an existing verified contact.
                    if item.get("verification_status") == "verified":
                        existing.verification_status = "verified"
                        existing.verification_method = (
                            item.get("verification_method")
                            or existing.verification_method
                        )
                        existing.verified_at = (
                            item.get("verified_at")
                            or existing.verified_at
                        )
                        existing.source_url = (
                            item.get("source_url")
                            or existing.source_url
                        )
                        existing.source_name = (
                            item.get("source_name")
                            or existing.source_name
                        )

                    report["sources"] += ensure_contact_evidence(
                        session,
                        founder,
                        existing,
                        item,
                    )

                else:
                    contact = FounderContact(
                        id=uuid4(),
                        founder_id=founder.id,
                        email=email,
                        email_type=item.get("email_type"),
                        verification_status="verified",
                        verification_method=item.get(
                            "verification_method"
                        ),
                        verified_at=item.get("verified_at"),
                        source_url=item.get("source_url"),
                        source_name=item.get("source_name"),
                    )

                    session.add(contact)
                    session.flush()

                    report["contacts"] += 1

                    report["sources"] += ensure_contact_evidence(
                        session,
                        founder,
                        contact,
                        item,
                    )

        return report

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()