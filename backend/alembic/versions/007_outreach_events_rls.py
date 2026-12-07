"""Restrict direct access to outreach audit events.

Revision ID: 007_outreach_events_rls
Revises: 006_outreach_events
"""

from alembic import op


revision = "007_outreach_events_rls"
down_revision = "006_outreach_events"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("ALTER TABLE outreach_events ENABLE ROW LEVEL SECURITY")
    op.execute("REVOKE ALL ON TABLE outreach_events FROM anon, authenticated")
    op.execute("DROP POLICY IF EXISTS outreach_events_server_all ON outreach_events")
    op.execute(
        "CREATE POLICY outreach_events_server_all ON outreach_events "
        "FOR ALL TO service_role USING (true) WITH CHECK (true)"
    )


def downgrade() -> None:
    # Keep RLS enabled and browser roles revoked when rolling back the policy change.
    op.execute("DROP POLICY IF EXISTS outreach_events_server_all ON outreach_events")
