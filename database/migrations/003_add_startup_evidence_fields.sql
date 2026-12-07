ALTER TABLE startups ADD COLUMN IF NOT EXISTS operating_status VARCHAR(100);
ALTER TABLE startups ADD COLUMN IF NOT EXISTS india_origin_status VARCHAR(100);
ALTER TABLE startups ADD COLUMN IF NOT EXISTS country_origin VARCHAR(100);
ALTER TABLE startups ADD COLUMN IF NOT EXISTS founding_year INTEGER;
ALTER TABLE startups ADD COLUMN IF NOT EXISTS latest_funding_stage VARCHAR(100);
ALTER TABLE startups ADD COLUMN IF NOT EXISTS company_identity_confidence NUMERIC(5,2);
ALTER TABLE startups ADD COLUMN IF NOT EXISTS operating_status_confidence NUMERIC(5,2);
ALTER TABLE startups ADD COLUMN IF NOT EXISTS startup_stage_confidence NUMERIC(5,2);
ALTER TABLE startups ADD COLUMN IF NOT EXISTS founder_identity_confidence NUMERIC(5,2);
ALTER TABLE startups ADD COLUMN IF NOT EXISTS contact_evidence_confidence NUMERIC(5,2);

ALTER TABLE startups DROP CONSTRAINT IF EXISTS ck_startups_operating_status;
ALTER TABLE startups ADD CONSTRAINT ck_startups_operating_status
    CHECK (operating_status IS NULL OR operating_status IN (
        'confirmed_operating', 'not_operating', 'needs_review'
    ));

ALTER TABLE startups DROP CONSTRAINT IF EXISTS ck_startups_india_origin_status;
ALTER TABLE startups ADD CONSTRAINT ck_startups_india_origin_status
    CHECK (india_origin_status IS NULL OR india_origin_status IN (
        'confirmed', 'not_confirmed', 'needs_review'
    ));
