ALTER TABLE outreach_events ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON TABLE outreach_events FROM anon, authenticated;

DROP POLICY IF EXISTS outreach_events_server_all ON outreach_events;
CREATE POLICY outreach_events_server_all
    ON outreach_events FOR ALL TO service_role
    USING (true)
    WITH CHECK (true);
