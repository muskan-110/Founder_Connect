-- FounderConnect startup-stage and company-category migration.

ALTER TABLE startups ADD COLUMN IF NOT EXISTS startup_stage VARCHAR(100);
ALTER TABLE startups ADD COLUMN IF NOT EXISTS company_category VARCHAR(100);

ALTER TABLE startups DROP CONSTRAINT IF EXISTS ck_startups_startup_stage;
ALTER TABLE startups ADD CONSTRAINT ck_startups_startup_stage
    CHECK (startup_stage IS NULL OR startup_stage IN (
        'pre_seed', 'seed', 'series_a', 'series_b', 'needs_review', 'scale_up'
    ));

ALTER TABLE startups DROP CONSTRAINT IF EXISTS ck_startups_company_category;
ALTER TABLE startups ADD CONSTRAINT ck_startups_company_category
    CHECK (company_category IS NULL OR company_category IN (
        'early_stage_startup', 'emerging_technology', 'scale_up', 'needs_review'
    ));

CREATE INDEX IF NOT EXISTS ix_startups_startup_stage ON startups(startup_stage);
CREATE INDEX IF NOT EXISTS ix_startups_company_category ON startups(company_category);
