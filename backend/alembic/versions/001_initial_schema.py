"""Initial FounderConnect schema.

Revision ID: 001_initial_schema
Revises:
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "startups",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("domain", sa.Text()),
        sa.Column("domain_normalized", sa.Text()),
        sa.Column("website", sa.Text()),
        sa.Column("description", sa.Text()),
        sa.Column("industry", sa.String(255)),
        sa.Column("location", sa.String(255)),
        sa.Column("stage", sa.String(100)),
        sa.Column("tech_stack", postgresql.ARRAY(sa.String(255))),
        sa.Column("careers_url", sa.Text()),
        sa.Column("source_url", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_startups_domain_normalized", "startups", ["domain_normalized"], unique=True)
    op.create_index("ix_startups_name", "startups", ["name"])
    op.create_index("ix_startups_industry", "startups", ["industry"])

    op.create_table(
        "founders",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("linkedin_url", sa.Text()),
        sa.Column("linkedin_url_normalized", sa.Text()),
        sa.Column("bio", sa.Text()),
        sa.Column("location", sa.String(255)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_founders_full_name", "founders", ["full_name"])
    op.create_index("ix_founders_location", "founders", ["location"])
    op.create_index("ix_founders_linkedin_normalized", "founders", ["linkedin_url_normalized"], unique=True)

    op.create_table(
        "startup_founders",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("startup_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("startups.id", ondelete="CASCADE"), nullable=False),
        sa.Column("founder_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("founders.id", ondelete="CASCADE"), nullable=False),
        sa.Column("designation", sa.String(255)),
        sa.Column("role_status", sa.String(50)),
        sa.Column("is_current", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("start_date", sa.Date()),
        sa.Column("end_date", sa.Date()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.UniqueConstraint("startup_id", "founder_id", name="uq_startup_founders_pair"),
    )
    op.create_index("ix_startup_founders_founder_id", "startup_founders", ["founder_id"])

    op.create_table(
        "founder_contacts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("founder_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("founders.id", ondelete="CASCADE"), nullable=False),
        sa.Column("email", sa.String(320)),
        sa.Column("email_type", sa.String(100)),
        sa.Column("verification_status", sa.String(20), server_default="unknown", nullable=False),
        sa.Column("verification_method", sa.Text()),
        sa.Column("verified_at", sa.DateTime(timezone=True)),
        sa.Column("source_url", sa.Text()),
        sa.Column("source_name", sa.String(255)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("verification_status IN ('verified', 'unverified', 'invalid', 'unknown')", name="ck_founder_contacts_verification_status"),
        sa.CheckConstraint("verification_status != 'verified' OR verification_method IS NOT NULL", name="ck_founder_contacts_verified_evidence"),
    )
    op.create_index("ix_founder_contacts_founder_id", "founder_contacts", ["founder_id"])
    op.create_index("ix_founder_contacts_email", "founder_contacts", ["email"])

    op.create_table(
        "sources",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("startup_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("startups.id", ondelete="CASCADE")),
        sa.Column("founder_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("founders.id", ondelete="CASCADE")),
        sa.Column("founder_contact_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("founder_contacts.id", ondelete="CASCADE")),
        sa.Column("source_url", sa.Text(), nullable=False),
        sa.Column("source_type", sa.String(100)),
        sa.Column("information_found", sa.Text()),
        sa.Column("accessed_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    for column in ("startup_id", "founder_id", "founder_contact_id"):
        op.create_index(f"ix_sources_{column}", "sources", [column])

    op.create_table(
        "user_profiles",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("auth_user_id", postgresql.UUID(as_uuid=True)),
        sa.Column("full_name", sa.String(255)),
        sa.Column("email", sa.String(320)),
        sa.Column("education", sa.Text()),
        sa.Column("skills", postgresql.ARRAY(sa.String(255))),
        sa.Column("interests", postgresql.ARRAY(sa.String(255))),
        sa.Column("experience", postgresql.JSONB()),
        sa.Column("career_goal", sa.Text()),
        sa.Column("resume_text", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_user_profiles_email", "user_profiles", ["email"])
    op.create_index("ix_user_profiles_auth_user_id", "user_profiles", ["auth_user_id"], unique=True)

    op.create_table(
        "outreach",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_profile_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("user_profiles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("founder_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("founders.id", ondelete="CASCADE"), nullable=False),
        sa.Column("subject", sa.Text()),
        sa.Column("email_body", sa.Text()),
        sa.Column("match_score", sa.Numeric(5, 2)),
        sa.Column("status", sa.String(20), server_default="drafted", nullable=False),
        sa.Column("test_recipient_email", sa.String(320)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("status IN ('drafted', 'approved', 'test_sent', 'sent', 'replied', 'follow_up', 'closed')", name="ck_outreach_status"),
        sa.CheckConstraint("match_score IS NULL OR (match_score >= 0 AND match_score <= 100)", name="ck_outreach_match_score"),
    )
    op.create_index("ix_outreach_user_profile_id", "outreach", ["user_profile_id"])
    op.create_index("ix_outreach_founder_id", "outreach", ["founder_id"])
    op.create_index("ix_outreach_status", "outreach", ["status"])

    op.execute("""
    CREATE OR REPLACE FUNCTION set_updated_at() RETURNS trigger AS $$
    BEGIN
        NEW.updated_at = now();
        RETURN NEW;
    END;
    $$ LANGUAGE plpgsql;
    """)
    for table in ("startups", "founders", "user_profiles", "outreach"):
        op.execute(sa.text(f"CREATE TRIGGER trg_{table}_updated_at BEFORE UPDATE ON {table} FOR EACH ROW EXECUTE FUNCTION set_updated_at();"))

    op.execute("""
    CREATE OR REPLACE FUNCTION normalize_startup_domain() RETURNS trigger AS $$
    BEGIN
        NEW.domain_normalized := lower(regexp_replace(trim(coalesce(NEW.domain, '')), '^https?://', '', 'i'));
        NEW.domain_normalized := regexp_replace(NEW.domain_normalized, '^www\\.', '', 'i');
        NEW.domain_normalized := split_part(regexp_replace(NEW.domain_normalized, '/.*$', ''), ':', 1);
        IF NEW.domain_normalized = '' THEN NEW.domain_normalized := NULL; END IF;
        RETURN NEW;
    END;
    $$ LANGUAGE plpgsql;
    """)
    op.execute("CREATE TRIGGER trg_startups_normalize_domain BEFORE INSERT OR UPDATE OF domain ON startups FOR EACH ROW EXECUTE FUNCTION normalize_startup_domain();")

    op.execute("""
    CREATE OR REPLACE FUNCTION normalize_linkedin_url() RETURNS trigger AS $$
    BEGIN
        NEW.linkedin_url_normalized := lower(trim(coalesce(NEW.linkedin_url, '')));
        NEW.linkedin_url_normalized := regexp_replace(NEW.linkedin_url_normalized, '^https?://(www\\.)?', 'linkedin.com/', 'i');
        NEW.linkedin_url_normalized := regexp_replace(NEW.linkedin_url_normalized, '/+$', '');
        IF NEW.linkedin_url_normalized = '' THEN NEW.linkedin_url_normalized := NULL; END IF;
        RETURN NEW;
    END;
    $$ LANGUAGE plpgsql;
    """)
    op.execute("CREATE TRIGGER trg_founders_normalize_linkedin BEFORE INSERT OR UPDATE OF linkedin_url ON founders FOR EACH ROW EXECUTE FUNCTION normalize_linkedin_url();")

    for table in ("startups", "founders", "startup_founders", "founder_contacts", "sources", "user_profiles", "outreach"):
        op.execute(sa.text(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY"))
        op.execute(sa.text(
            f"CREATE POLICY {table}_server_all ON {table} FOR ALL TO service_role "
            "USING (true) WITH CHECK (true)"
        ))

    op.execute(sa.text(
        "CREATE POLICY startups_public_read ON startups FOR SELECT TO anon, authenticated USING (true)"
    ))
    op.execute(sa.text(
        "CREATE POLICY founders_public_read ON founders FOR SELECT TO anon, authenticated USING (true)"
    ))
    op.execute(sa.text(
        "CREATE POLICY startup_founders_public_read ON startup_founders FOR SELECT TO anon, authenticated USING (true)"
    ))
    op.execute(sa.text(
        "CREATE POLICY user_profiles_owner_select ON user_profiles FOR SELECT TO authenticated "
        "USING (auth_user_id = auth.uid())"
    ))
    op.execute(sa.text(
        "CREATE POLICY user_profiles_owner_insert ON user_profiles FOR INSERT TO authenticated "
        "WITH CHECK (auth_user_id = auth.uid())"
    ))
    op.execute(sa.text(
        "CREATE POLICY user_profiles_owner_update ON user_profiles FOR UPDATE TO authenticated "
        "USING (auth_user_id = auth.uid()) WITH CHECK (auth_user_id = auth.uid())"
    ))
    op.execute(sa.text(
        "CREATE POLICY user_profiles_owner_delete ON user_profiles FOR DELETE TO authenticated "
        "USING (auth_user_id = auth.uid())"
    ))
    outreach_access = """
        EXISTS (
            SELECT 1
            FROM user_profiles
            WHERE user_profiles.id = outreach.user_profile_id
              AND user_profiles.auth_user_id = auth.uid()
        )
    """
    op.execute(sa.text(
        "CREATE POLICY outreach_owner_select ON outreach FOR SELECT TO authenticated "
        f"USING ({outreach_access})"
    ))
    op.execute(sa.text(
        "CREATE POLICY outreach_owner_insert ON outreach FOR INSERT TO authenticated "
        f"WITH CHECK ({outreach_access})"
    ))
    op.execute(sa.text(
        "CREATE POLICY outreach_owner_update ON outreach FOR UPDATE TO authenticated "
        f"USING ({outreach_access}) WITH CHECK ({outreach_access})"
    ))
    op.execute(sa.text(
        "CREATE POLICY outreach_owner_delete ON outreach FOR DELETE TO authenticated "
        f"USING ({outreach_access})"
    ))
    op.execute(sa.text(
        "REVOKE ALL ON TABLE startups, founders, startup_founders, founder_contacts, sources, "
        "user_profiles, outreach FROM anon, authenticated"
    ))
    op.execute(sa.text(
        "GRANT SELECT ON startups, founders, startup_founders TO anon, authenticated"
    ))
    op.execute(sa.text(
        "GRANT SELECT, INSERT, UPDATE, DELETE ON user_profiles TO authenticated"
    ))
    op.execute(sa.text(
        "GRANT SELECT, INSERT, UPDATE, DELETE ON outreach TO authenticated"
    ))


def downgrade() -> None:
    op.drop_table("outreach")
    op.drop_table("user_profiles")
    op.drop_table("sources")
    op.drop_table("founder_contacts")
    op.drop_table("startup_founders")
    op.drop_table("founders")
    op.drop_table("startups")
    op.execute("DROP FUNCTION IF EXISTS normalize_linkedin_url()")
    op.execute("DROP FUNCTION IF EXISTS normalize_startup_domain()")
    op.execute("DROP FUNCTION IF EXISTS set_updated_at()")
