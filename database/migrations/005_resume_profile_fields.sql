ALTER TABLE user_profiles ADD COLUMN IF NOT EXISTS university VARCHAR(255);
ALTER TABLE user_profiles ADD COLUMN IF NOT EXISTS projects JSONB;
ALTER TABLE user_profiles ADD COLUMN IF NOT EXISTS certifications VARCHAR(255)[];
ALTER TABLE user_profiles ADD COLUMN IF NOT EXISTS resume_storage_path TEXT;
ALTER TABLE user_profiles ADD COLUMN IF NOT EXISTS resume_original_filename VARCHAR(255);
ALTER TABLE user_profiles ADD COLUMN IF NOT EXISTS resume_mime_type VARCHAR(100);
ALTER TABLE user_profiles ADD COLUMN IF NOT EXISTS resume_size_bytes INTEGER;

ALTER TABLE user_profiles DROP CONSTRAINT IF EXISTS ck_user_profiles_resume_size;
ALTER TABLE user_profiles ADD CONSTRAINT ck_user_profiles_resume_size
    CHECK (resume_size_bytes IS NULL OR resume_size_bytes BETWEEN 1 AND 5242880);
