"""Tests for Supabase RLS migration declarations."""

from pathlib import Path


def test_initial_migration_enables_rls_for_every_table() -> None:
    migration = (
        Path(__file__).resolve().parents[2]
        / "database"
        / "migrations"
        / "001_initial_schema.sql"
    ).read_text(encoding="utf-8")

    for table in (
        "startups",
        "founders",
        "startup_founders",
        "founder_contacts",
        "sources",
        "user_profiles",
        "outreach",
    ):
        assert f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;" in migration


def test_personal_tables_have_owner_policies() -> None:
    migration = (
        Path(__file__).resolve().parents[2]
        / "database"
        / "migrations"
        / "001_initial_schema.sql"
    ).read_text(encoding="utf-8")

    assert "user_profiles_owner_select" in migration
    assert "outreach_owner_select" in migration
    assert "auth_user_id = auth.uid()" in migration
    assert "outreach.user_profile_id" in migration


def test_outreach_events_migration_restricts_browser_roles() -> None:
    base = Path(__file__).resolve().parents[2]
    alembic_migration = (
        base / "backend" / "alembic" / "versions" / "007_outreach_events_rls.py"
    ).read_text(encoding="utf-8")
    sql_migration = (
        base / "database" / "migrations" / "007_outreach_events_rls.sql"
    ).read_text(encoding="utf-8")

    for migration in (alembic_migration, sql_migration):
        assert "outreach_events ENABLE ROW LEVEL SECURITY" in migration
        assert "REVOKE ALL ON TABLE outreach_events FROM anon, authenticated" in migration
        assert "outreach_events_server_all" in migration
        assert "TO service_role" in migration

    assert "007_outreach_events_rls" in alembic_migration
    assert "006_outreach_events" in alembic_migration
