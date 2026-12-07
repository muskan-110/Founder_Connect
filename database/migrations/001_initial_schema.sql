-- FounderConnect initial PostgreSQL/Supabase schema
-- Primary setup script for Supabase SQL Editor.

CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS trigger AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION normalize_startup_domain()
RETURNS trigger AS $$
BEGIN
    NEW.domain_normalized := lower(trim(coalesce(NEW.domain, '')));
    NEW.domain_normalized := regexp_replace(NEW.domain_normalized, '^https?://', '', 'i');
    NEW.domain_normalized := regexp_replace(NEW.domain_normalized, '^www\.', '', 'i');
    NEW.domain_normalized := split_part(regexp_replace(NEW.domain_normalized, '/.*$', ''), ':', 1);
    IF NEW.domain_normalized = '' THEN NEW.domain_normalized := NULL; END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION normalize_linkedin_url()
RETURNS trigger AS $$
BEGIN
    NEW.linkedin_url_normalized := lower(trim(coalesce(NEW.linkedin_url, '')));
    NEW.linkedin_url_normalized := regexp_replace(NEW.linkedin_url_normalized, '^https?://(www\.)?', 'linkedin.com/', 'i');
    NEW.linkedin_url_normalized := regexp_replace(NEW.linkedin_url_normalized, '/+$', '');
    IF NEW.linkedin_url_normalized = '' THEN NEW.linkedin_url_normalized := NULL; END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TABLE startups (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    website TEXT,
    domain TEXT,
    domain_normalized TEXT,
    description TEXT,
    industry VARCHAR(255),
    location VARCHAR(255),
    stage VARCHAR(100),
    tech_stack TEXT[],
    careers_url TEXT,
    source_url TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT ck_startups_normalized_domain
        CHECK (domain_normalized IS NULL OR domain_normalized = lower(btrim(domain_normalized)))
);
CREATE UNIQUE INDEX ix_startups_domain_normalized ON startups(domain_normalized) WHERE domain_normalized IS NOT NULL;
CREATE INDEX ix_startups_name ON startups(name);
CREATE INDEX ix_startups_industry ON startups(industry);
CREATE TRIGGER trg_startups_normalize_domain
    BEFORE INSERT OR UPDATE OF domain ON startups
    FOR EACH ROW EXECUTE FUNCTION normalize_startup_domain();
CREATE TRIGGER trg_startups_updated_at
    BEFORE UPDATE ON startups
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TABLE founders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name VARCHAR(255) NOT NULL,
    linkedin_url TEXT,
    linkedin_url_normalized TEXT,
    bio TEXT,
    location VARCHAR(255),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT ck_founders_normalized_linkedin
        CHECK (linkedin_url_normalized IS NULL OR linkedin_url_normalized = lower(btrim(linkedin_url_normalized)))
);
CREATE UNIQUE INDEX ix_founders_linkedin_normalized ON founders(linkedin_url_normalized) WHERE linkedin_url_normalized IS NOT NULL;
CREATE INDEX ix_founders_full_name ON founders(full_name);
CREATE INDEX ix_founders_location ON founders(location);
CREATE TRIGGER trg_founders_normalize_linkedin
    BEFORE INSERT OR UPDATE OF linkedin_url ON founders
    FOR EACH ROW EXECUTE FUNCTION normalize_linkedin_url();
CREATE TRIGGER trg_founders_updated_at
    BEFORE UPDATE ON founders
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TABLE startup_founders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    startup_id UUID NOT NULL REFERENCES startups(id) ON DELETE CASCADE,
    founder_id UUID NOT NULL REFERENCES founders(id) ON DELETE CASCADE,
    designation VARCHAR(255),
    role_status VARCHAR(50),
    is_current BOOLEAN NOT NULL DEFAULT TRUE,
    start_date DATE,
    end_date DATE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_startup_founders_pair UNIQUE (startup_id, founder_id)
);
CREATE INDEX ix_startup_founders_founder_id ON startup_founders(founder_id);

CREATE TABLE founder_contacts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    founder_id UUID NOT NULL REFERENCES founders(id) ON DELETE CASCADE,
    email VARCHAR(320),
    email_type VARCHAR(100),
    verification_status VARCHAR(20) NOT NULL DEFAULT 'unknown',
    verification_method TEXT,
    verified_at TIMESTAMPTZ,
    source_url TEXT,
    source_name VARCHAR(255),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT ck_founder_contacts_verification_status
        CHECK (verification_status IN ('verified', 'unverified', 'invalid', 'unknown')),
    CONSTRAINT ck_founder_contacts_verified_evidence
        CHECK (verification_status != 'verified' OR verification_method IS NOT NULL)
);
CREATE INDEX ix_founder_contacts_founder_id ON founder_contacts(founder_id);
CREATE INDEX ix_founder_contacts_email ON founder_contacts(email);

CREATE TABLE sources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    startup_id UUID REFERENCES startups(id) ON DELETE CASCADE,
    founder_id UUID REFERENCES founders(id) ON DELETE CASCADE,
    founder_contact_id UUID REFERENCES founder_contacts(id) ON DELETE CASCADE,
    source_url TEXT NOT NULL,
    source_type VARCHAR(100),
    information_found TEXT,
    accessed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX ix_sources_startup_id ON sources(startup_id);
CREATE INDEX ix_sources_founder_id ON sources(founder_id);
CREATE INDEX ix_sources_founder_contact_id ON sources(founder_contact_id);

CREATE TABLE user_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    auth_user_id UUID,
    full_name VARCHAR(255),
    email VARCHAR(320),
    education TEXT,
    skills TEXT[],
    interests TEXT[],
    experience JSONB,
    career_goal TEXT,
    resume_text TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX ix_user_profiles_email ON user_profiles(email);
CREATE UNIQUE INDEX ix_user_profiles_auth_user_id ON user_profiles(auth_user_id) WHERE auth_user_id IS NOT NULL;
CREATE TRIGGER trg_user_profiles_updated_at
    BEFORE UPDATE ON user_profiles
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TABLE outreach (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_profile_id UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
    founder_id UUID NOT NULL REFERENCES founders(id) ON DELETE CASCADE,
    subject TEXT,
    email_body TEXT,
    match_score NUMERIC(5,2),
    status VARCHAR(20) NOT NULL DEFAULT 'drafted',
    test_recipient_email VARCHAR(320),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT ck_outreach_status
        CHECK (status IN ('drafted', 'approved', 'test_sent', 'sent', 'replied', 'follow_up', 'closed')),
    CONSTRAINT ck_outreach_match_score
        CHECK (match_score IS NULL OR (match_score >= 0 AND match_score <= 100))
);
CREATE INDEX ix_outreach_user_profile_id ON outreach(user_profile_id);
CREATE INDEX ix_outreach_founder_id ON outreach(founder_id);
CREATE INDEX ix_outreach_status ON outreach(status);
CREATE TRIGGER trg_outreach_updated_at
    BEFORE UPDATE ON outreach
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- Row Level Security
-- FastAPI should use a server-side PostgreSQL role or the Supabase service role.
-- Browser clients must use the restricted anon/authenticated roles.
ALTER TABLE startups ENABLE ROW LEVEL SECURITY;
ALTER TABLE founders ENABLE ROW LEVEL SECURITY;
ALTER TABLE startup_founders ENABLE ROW LEVEL SECURITY;
ALTER TABLE founder_contacts ENABLE ROW LEVEL SECURITY;
ALTER TABLE sources ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE outreach ENABLE ROW LEVEL SECURITY;

-- Public discovery data. Contact details and evidence sources are intentionally not public.
CREATE POLICY startups_public_read
    ON startups FOR SELECT
    TO anon, authenticated
    USING (true);

CREATE POLICY founders_public_read
    ON founders FOR SELECT
    TO anon, authenticated
    USING (true);

CREATE POLICY startup_founders_public_read
    ON startup_founders FOR SELECT
    TO anon, authenticated
    USING (true);

-- User-owned profile and outreach data.
CREATE POLICY user_profiles_owner_select
    ON user_profiles FOR SELECT
    TO authenticated
    USING (auth_user_id = auth.uid());

CREATE POLICY user_profiles_owner_insert
    ON user_profiles FOR INSERT
    TO authenticated
    WITH CHECK (auth_user_id = auth.uid());

CREATE POLICY user_profiles_owner_update
    ON user_profiles FOR UPDATE
    TO authenticated
    USING (auth_user_id = auth.uid())
    WITH CHECK (auth_user_id = auth.uid());

CREATE POLICY user_profiles_owner_delete
    ON user_profiles FOR DELETE
    TO authenticated
    USING (auth_user_id = auth.uid());

CREATE POLICY outreach_owner_select
    ON outreach FOR SELECT
    TO authenticated
    USING (
        EXISTS (
            SELECT 1
            FROM user_profiles
            WHERE user_profiles.id = outreach.user_profile_id
              AND user_profiles.auth_user_id = auth.uid()
        )
    );

CREATE POLICY outreach_owner_insert
    ON outreach FOR INSERT
    TO authenticated
    WITH CHECK (
        EXISTS (
            SELECT 1
            FROM user_profiles
            WHERE user_profiles.id = outreach.user_profile_id
              AND user_profiles.auth_user_id = auth.uid()
        )
    );

CREATE POLICY outreach_owner_update
    ON outreach FOR UPDATE
    TO authenticated
    USING (
        EXISTS (
            SELECT 1
            FROM user_profiles
            WHERE user_profiles.id = outreach.user_profile_id
              AND user_profiles.auth_user_id = auth.uid()
        )
    )
    WITH CHECK (
        EXISTS (
            SELECT 1
            FROM user_profiles
            WHERE user_profiles.id = outreach.user_profile_id
              AND user_profiles.auth_user_id = auth.uid()
        )
    );

CREATE POLICY outreach_owner_delete
    ON outreach FOR DELETE
    TO authenticated
    USING (
        EXISTS (
            SELECT 1
            FROM user_profiles
            WHERE user_profiles.id = outreach.user_profile_id
              AND user_profiles.auth_user_id = auth.uid()
        )
    );

-- Trusted server operations are not granted to browser roles and use a direct
-- PostgreSQL role or service role. Explicit service_role policies document that trust boundary.
CREATE POLICY startups_server_all
    ON startups FOR ALL TO service_role USING (true) WITH CHECK (true);
CREATE POLICY founders_server_all
    ON founders FOR ALL TO service_role USING (true) WITH CHECK (true);
CREATE POLICY startup_founders_server_all
    ON startup_founders FOR ALL TO service_role USING (true) WITH CHECK (true);
CREATE POLICY founder_contacts_server_all
    ON founder_contacts FOR ALL TO service_role USING (true) WITH CHECK (true);
CREATE POLICY sources_server_all
    ON sources FOR ALL TO service_role USING (true) WITH CHECK (true);
CREATE POLICY user_profiles_server_all
    ON user_profiles FOR ALL TO service_role USING (true) WITH CHECK (true);
CREATE POLICY outreach_server_all
    ON outreach FOR ALL TO service_role USING (true) WITH CHECK (true);

-- Restrict table privileges as well as RLS policy visibility.
REVOKE ALL ON TABLE
    startups, founders, startup_founders, founder_contacts, sources,
    user_profiles, outreach
FROM anon, authenticated;

GRANT SELECT ON startups, founders, startup_founders TO anon, authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON user_profiles TO authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON outreach TO authenticated;
