ALTER TABLE startups ADD COLUMN IF NOT EXISTS research_disposition VARCHAR(50);
ALTER TABLE startups ADD COLUMN IF NOT EXISTS research_stage VARCHAR(100);
ALTER TABLE startups ADD COLUMN IF NOT EXISTS research_category VARCHAR(100);
ALTER TABLE startups ADD COLUMN IF NOT EXISTS research_operating_status VARCHAR(100);
ALTER TABLE startups ADD COLUMN IF NOT EXISTS research_india_origin_status VARCHAR(100);
CREATE INDEX IF NOT EXISTS ix_startups_research_disposition ON startups(research_disposition);
