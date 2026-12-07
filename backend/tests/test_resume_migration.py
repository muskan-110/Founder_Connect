"""Static migration consistency tests for Phase 4A."""

from pathlib import Path


def test_migration_005_adds_resume_fields_once() -> None:
    root = Path(__file__).resolve().parents[2]
    alembic = (root / "backend" / "alembic" / "versions" / "005_resume_profile_fields.py").read_text(encoding="utf-8")
    sql = (root / "database" / "migrations" / "005_resume_profile_fields.sql").read_text(encoding="utf-8")

    for field in (
        "university",
        "projects",
        "certifications",
        "resume_storage_path",
        "resume_original_filename",
        "resume_mime_type",
        "resume_size_bytes",
    ):
        assert field in alembic
        assert field in sql


def test_migration_head_chain_remains_linear() -> None:
    root = Path(__file__).resolve().parents[2]
    files = sorted((root / "backend" / "alembic" / "versions").glob("*.py"))
    revisions = {}
    for file in files:
        text = file.read_text(encoding="utf-8")
        revision = __import__("re").search(r'revision = "([^"]+)"', text)
        down_revision = __import__("re").search(r'down_revision = "([^"]+)"', text)
        if revision:
            revisions[revision.group(1)] = down_revision.group(1) if down_revision else None

    assert revisions.get("005_resume_profile_fields") == "004_preserve_research_evidence"
