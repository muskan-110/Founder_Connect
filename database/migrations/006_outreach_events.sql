CREATE TABLE IF NOT EXISTS outreach_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    outreach_id UUID NOT NULL REFERENCES outreach(id) ON DELETE CASCADE,
    event_type VARCHAR(50) NOT NULL,
    previous_status VARCHAR(20),
    new_status VARCHAR(20),
    details TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_outreach_events_outreach_id ON outreach_events(outreach_id);
CREATE INDEX IF NOT EXISTS ix_outreach_events_created_at ON outreach_events(created_at);

ALTER TABLE outreach DROP CONSTRAINT IF EXISTS ck_outreach_status;
ALTER TABLE outreach ADD CONSTRAINT ck_outreach_status
    CHECK (status IN ('drafted', 'approved', 'test_sent', 'sent', 'replied', 'follow_up', 'closed'));
