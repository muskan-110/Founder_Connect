"""SQLAlchemy model metadata tests."""

from app.database import Base
import app.models


def test_all_tables_are_registered() -> None:
    expected = {
        "startups",
        "founders",
        "startup_founders",
        "founder_contacts",
        "sources",
        "user_profiles",
        "outreach",
    }
    assert expected.issubset(set(Base.metadata.tables))


def test_relationships_are_defined() -> None:
    from app.models import Startup, Founder, StartupFounder, FounderContact, Source, UserProfile, Outreach

    assert "startup_founders" in Startup.__mapper__.relationships
    assert "startup" in StartupFounder.__mapper__.relationships
    assert "founder" in StartupFounder.__mapper__.relationships
    assert "contacts" in Founder.__mapper__.relationships
    assert "startup" in Source.__mapper__.relationships
    assert "founder" in Source.__mapper__.relationships
    assert "founder_contact" in Source.__mapper__.relationships
    assert "outreach" in UserProfile.__mapper__.relationships
    assert "founder" in Outreach.__mapper__.relationships


def test_constraints_are_registered() -> None:
    tables = Base.metadata.tables
    assert any(c.name == "uq_startup_founders_pair" for c in tables["startup_founders"].constraints)
    assert any(c.name == "ck_founder_contacts_verification_status" for c in tables["founder_contacts"].constraints)
    assert any(c.name == "ck_outreach_status" for c in tables["outreach"].constraints)


def test_user_profile_has_auth_user_owner() -> None:
    from app.models import UserProfile

    assert "auth_user_id" in UserProfile.__table__.columns


def test_user_profile_has_resume_fields() -> None:
    from app.models import UserProfile

    for field in (
        "university",
        "projects",
        "certifications",
        "resume_storage_path",
        "resume_original_filename",
        "resume_mime_type",
        "resume_size_bytes",
    ):
        assert field in UserProfile.__table__.columns
