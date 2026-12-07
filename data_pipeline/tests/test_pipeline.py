import json
import tempfile
from pathlib import Path

from data_pipeline.discovery.startup_directories import PublicOfficialPagesAdapter
from data_pipeline.extraction.contact_extractor import extract_emails
from data_pipeline.extraction.startup_extractor import extract_site_identity
from data_pipeline.processing.confidence_scorer import email_confidence, founder_confidence
from data_pipeline.processing.data_cleaner import normalize_domain, normalize_website
from data_pipeline.processing.deduplicator import deduplicate_founders, deduplicate_startups
from data_pipeline.processing.validator import validate_email_syntax
from data_pipeline.processing.classification import classify_stage, is_primary_startup_candidate
from data_pipeline.processing.evidence_validator import validate_operating_status, validate_stage, validate_confidence
from data_pipeline.processing.researched_dataset_adapter import merge_researched_dataset
from data_pipeline.database.supabase_importer import (
    ensure_contact_evidence,
    is_active_founder_role,
    is_active_startup,
)
from data_pipeline.review.approval_manager import set_status
from data_pipeline import main as pipeline_main
from data_pipeline.main import merge_import_records


def test_public_adapter_returns_bounded_real_source_records() -> None:
    records = PublicOfficialPagesAdapter().discover()
    assert 15 <= len(records) <= 20
    assert all(record.source_url.startswith("https://") for record in records)
    assert all(record.sources for record in records)
    assert all(record.company_category in {"early_stage_startup", "emerging_technology"} for record in records)
    assert all(record.startup_stage == "needs_review" for record in records)


def test_unsupported_stage_is_not_classified_as_early_stage() -> None:
    assert classify_stage("series_c") == "needs_review"
    assert classify_stage("seed") == "seed"


def test_primary_candidates_exclude_listed_and_established_companies() -> None:
    assert not is_primary_startup_candidate(
        category="publicly_listed",
        publicly_listed=True,
        established_corporation=False,
        operating_evidence_url="https://example.com",
    )
    assert not is_primary_startup_candidate(
        category="early_stage_startup",
        publicly_listed=False,
        established_corporation=True,
        operating_evidence_url="https://example.com",
    )
    assert is_primary_startup_candidate(
        category="early_stage_startup",
        publicly_listed=False,
        established_corporation=False,
        operating_evidence_url="https://example.com",
    )


def test_operating_status_requires_evidence() -> None:
    assert validate_operating_status("confirmed_operating", 0) == "needs_review"
    assert validate_operating_status("confirmed_operating", 1) == "confirmed_operating"


def test_funding_stage_requires_source_evidence() -> None:
    assert validate_stage("series_a", 0) == "needs_review"
    assert validate_stage("series_a", 1) == "series_a"
    assert validate_stage("unknown", 2) == "needs_review"


def test_confidence_is_bounded() -> None:
    assert validate_confidence(-10) == 0
    assert validate_confidence(150) == 100


def test_official_website_does_not_confirm_operating_or_stage() -> None:
    assert validate_operating_status("confirmed_operating", 0) == "needs_review"
    assert validate_stage("seed", 0) == "needs_review"


def test_researched_dataset_merge_preserves_verification_and_exclusions() -> None:
    existing = {"startups": [], "founders": [], "contacts": [], "dataset_notes": []}
    incoming = {
        "startups": [{
            "name": "Example",
            "website": "https://example.com",
            "domain": "example.com",
            "approval_status": "reviewed_excluded",
            "operating_status": "acquired",
            "startup_stage": "acquired",
            "company_category": "acquired_company",
            "sources": [],
        }],
        "founders": [{
            "startup_name": "Example",
            "name": "Example Founder",
            "role": "Co-founder",
            "status": "former_or_acquired",
            "source_url": "https://example.com",
        }],
        "contacts": [{
            "startup_name": "Example",
            "founder_name": "Example Founder",
            "email": "founder@example.com",
            "email_type": "professional",
            "source": "Public directory",
            "source_url": "https://example.com/profile",
            "verification_status": "verified",
            "verification_method": "provider",
        }],
        "dataset_notes": ["Do not fabricate timestamps"],
    }
    merged = merge_researched_dataset(existing, incoming)
    startup = merged["startups"][0]
    assert startup["research_disposition"] == "reviewed_excluded"
    assert startup["approval_status"] == "needs_review"
    assert startup["research_stage"] == "acquired"
    assert merged["founders"][0]["role_status"] == "former_or_acquired"
    assert merged["founders"][0]["is_current"] is False
    contact = merged["contacts"][0]
    assert contact["verification_status"] == "verified"
    assert contact["verification_method"] == "provider"
    assert contact["verified_at"] is None
    assert contact["source_name"] == "Public directory"


def test_verified_contact_is_not_downgraded_by_incoming_unverified_data() -> None:
    existing = {
        "startups": [],
        "founders": [],
        "contacts": [{
            "startup_name": "Example",
            "founder_name": "Example Founder",
            "email": "founder@example.com",
            "verification_status": "verified",
            "verification_method": "apollo",
        }],
    }
    incoming = {
        "startups": [],
        "founders": [],
        "contacts": [{
            "startup_name": "Example",
            "founder_name": "Example Founder",
            "email": "founder@example.com",
            "verification_status": "unverified",
            "verification_method": "public_listing",
            "source": "Public listing",
            "source_url": None,
        }],
    }
    merged = merge_researched_dataset(existing, incoming)
    assert merged["contacts"][0]["verification_status"] == "verified"
    assert merged["contacts"][0]["verification_method"] == "apollo"


def test_researched_json_merges_expected_counts_without_changing_status() -> None:
    raw_path = Path(__file__).resolve().parents[1] / "data" / "raw" / "founderconnect_researched_dataset.json"
    incoming = json.loads(raw_path.read_text(encoding="utf-8"))
    existing = {"startups": [], "founders": [], "contacts": []}
    merged = merge_researched_dataset(existing, incoming)
    assert len(merged["startups"]) == 18
    assert len(merged["founders"]) == 45
    assert len(merged["contacts"]) == 17
    assert sum(x["research_disposition"] == "reviewed_excluded" for x in merged["startups"]) == 4
    assert all(x["approval_status"] == "needs_review" for x in merged["startups"])
    assert all(x["approval_status"] == "needs_review" for x in merged["founders"])
    assert all(x["approval_status"] == "needs_review" for x in merged["contacts"])


def test_migration_four_has_no_duplicate_column_additions() -> None:
    base = Path(__file__).resolve().parents[2]
    migration_one = (base / "backend" / "alembic" / "versions" / "001_initial_schema.py").read_text(encoding="utf-8")
    migration_four = (base / "backend" / "alembic" / "versions" / "004_preserve_research_evidence.py").read_text(encoding="utf-8")
    assert "sa.Column(\"role_status\"" not in migration_four
    assert "sa.Column(\"source_name\"" not in migration_four
    assert "sa.Column(\"role_status\"" in migration_one
    assert "sa.Column(\"source_name\"" in migration_one


def test_fresh_migration_chain_has_unique_classification_columns() -> None:
    base = Path(__file__).resolve().parents[2]
    columns = []
    for name in ("001_initial_schema.py", "002_add_startup_classification.py", "003_add_startup_evidence_fields.py", "004_preserve_research_evidence.py"):
        text = (base / "backend" / "alembic" / "versions" / name).read_text(encoding="utf-8")
        columns.extend(__import__("re").findall(r'sa\.Column\("([^"]+)"', text))
    duplicate_columns = [key for key, count in __import__("collections").Counter(columns).items() if count > 1]
    assert "startup_stage" not in duplicate_columns
    assert "company_category" not in duplicate_columns
    assert "role_status" not in duplicate_columns
    assert "source_name" not in duplicate_columns


def test_acquired_excluded_and_non_indian_records_are_inactive() -> None:
    assert not is_active_startup({"research_disposition": "reviewed_excluded"})
    assert not is_active_startup({"operating_status": "acquired", "research_operating_status": "acquired"})
    assert not is_active_startup({"india_origin_status": "not_confirmed", "research_india_origin_status": "not_indian_origin"})
    assert is_active_startup({"operating_status": "confirmed_operating", "india_origin_status": "confirmed"})


def test_former_and_unconfirmed_founders_are_filtered() -> None:
    assert is_active_founder_role({"role_status": "current", "is_current": True})
    assert not is_active_founder_role({"role_status": "former", "is_current": False})
    assert not is_active_founder_role({"role_status": "current_or_unconfirmed", "is_current": False})
    assert not is_active_founder_role({"role_status": "needs_review", "is_current": False})


def test_research_metadata_is_preserved_separately() -> None:
    incoming = {
        "startups": [{
            "name": "Example",
            "domain": "example.com",
            "approval_status": "reviewed_excluded",
            "operating_status": "acquired",
            "india_origin_status": "not_confirmed",
            "startup_stage": "pre_series_a",
            "company_category": "growth_stage_startup",
        }],
        "founders": [],
        "contacts": [],
    }
    merged = merge_researched_dataset({"startups": [], "founders": [], "contacts": []}, incoming)
    startup = merged["startups"][0]
    assert startup["research_operating_status"] == "acquired"
    assert startup["research_india_origin_status"] == "not_confirmed"
    assert startup["research_stage"] == "pre_series_a"
    assert startup["research_category"] == "growth_stage_startup"
    assert startup["operating_status"] == "needs_review"
    assert startup["startup_stage"] == "needs_review"
    assert startup["company_category"] == "needs_review"


class EvidenceMockSession:
    def __init__(self) -> None:
        self.added = []
        self.existing = None

    def scalar(self, statement):
        return self.existing

    def add(self, value) -> None:
        self.added.append(value)


def test_existing_contact_evidence_is_created_idempotently() -> None:
    session = EvidenceMockSession()
    founder = type("Founder", (), {"id": "founder-id"})()
    contact = type("Contact", (), {"id": "contact-id"})()
    item = {
        "source_name": "Apollo.io",
        "source_url": "https://example.com/evidence",
        "verification_evidence": "Provider result",
    }
    assert ensure_contact_evidence(session, founder, contact, item) == 1
    assert len(session.added) == 1
    session.existing = session.added[0]
    assert ensure_contact_evidence(session, founder, contact, item) == 0
    assert len(session.added) == 1


def test_missing_contact_source_url_is_not_fabricated() -> None:
    session = EvidenceMockSession()
    founder = type("Founder", (), {"id": "founder-id"})()
    contact = type("Contact", (), {"id": "contact-id"})()
    item = {"source_name": "Apollo.io", "source_url": None}
    assert ensure_contact_evidence(session, founder, contact, item) == 0
    assert session.added == []


def test_domain_and_website_normalization() -> None:
    assert normalize_domain("https://www.Example.com/products") == "example.com"
    assert normalize_website("https://www.example.com/?utm_source=test") == "https://example.com"


def test_startup_identity_is_normalized() -> None:
    result = extract_site_identity("Example", "https://www.example.com/")
    assert result["domain"] == "example.com"


def test_email_syntax_validation() -> None:
    assert validate_email_syntax("person@example.com")
    assert not validate_email_syntax("person@")


def test_only_explicit_emails_are_extracted() -> None:
    assert extract_emails("Contact press@example.com for press.") == ["press@example.com"]
    assert extract_emails("No contact address is published.") == []


def test_confidence_never_marks_email_verified() -> None:
    assert email_confidence(True, True, True) >= 90
    assert not founder_confidence(True, False, True) > 100


def test_deduplication_by_domain_and_name_association() -> None:
    records = PublicOfficialPagesAdapter().discover()
    unique, duplicates = deduplicate_startups(records + [records[0]])
    assert len(unique) == len(records)
    assert len(duplicates) == 1


def test_approval_status_persists_in_review_file() -> None:
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "review.json"
        path.write_text(json.dumps({"startups": [{"name": "Example"}], "founders": [], "contacts": []}), encoding="utf-8")
        set_status(path, "startups", 0, "approved")
        assert json.loads(path.read_text(encoding="utf-8"))["startups"][0]["approval_status"] == "approved"


def test_import_sources_include_researched_review_without_approving_records() -> None:
    primary = {
        "startups": [{"name": "Primary", "approval_status": "needs_review"}],
        "founders": [],
        "contacts": [],
    }
    researched = {
        "startups": [{"name": "Researched", "approval_status": "needs_review"}],
        "founders": [{"full_name": "Founder", "approval_status": "needs_review"}],
        "contacts": [{"email": "person@example.com", "approval_status": "needs_review"}],
    }

    combined = merge_import_records(primary, researched)

    assert [item["name"] for item in combined["startups"]] == ["Primary", "Researched"]
    assert combined["founders"] == researched["founders"]
    assert combined["contacts"] == researched["contacts"]
    assert all(
        item["approval_status"] == "needs_review"
        for records in combined.values()
        if isinstance(records, list)
        for item in records
    )
    assert primary["startups"] == [{"name": "Primary", "approval_status": "needs_review"}]


def test_researched_approval_updates_only_researched_review_file(tmp_path, monkeypatch) -> None:
    approved_dir = tmp_path / "approved"
    approved_dir.mkdir()
    review_path = approved_dir / "researched_merge_review.json"
    review_path.write_text(
        json.dumps({"startups": [{"name": "Example", "approval_status": "needs_review"}], "founders": [], "contacts": []}),
        encoding="utf-8",
    )
    monkeypatch.setattr(pipeline_main, "DATA_DIR", tmp_path)

    result = pipeline_main.approve("startups", 0, researched=True)

    assert result["startups"][0]["approval_status"] == "approved"
    assert json.loads(review_path.read_text(encoding="utf-8"))["startups"][0]["approval_status"] == "approved"
    assert not (tmp_path / "processed" / "records.json").exists()
