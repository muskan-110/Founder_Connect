"""Add audit history events for outreach workflows.

Revision ID: 006_outreach_events
Revises: 005_resume_profile_fields
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "006_outreach_events"
down_revision = "005_resume_profile_fields"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "outreach_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("outreach_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("outreach.id", ondelete="CASCADE"), nullable=False),
        sa.Column("event_type", sa.String(50), nullable=False),
        sa.Column("previous_status", sa.String(20)),
        sa.Column("new_status", sa.String(20)),
        sa.Column("details", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_outreach_events_outreach_id", "outreach_events", ["outreach_id"])
    op.create_index("ix_outreach_events_created_at", "outreach_events", ["created_at"])

    op.drop_constraint("ck_outreach_status", "outreach", type_="check")
    op.create_check_constraint(
        "ck_outreach_status",
        "outreach",
        "status IN ('drafted', 'approved', 'test_sent', 'sent', 'replied', 'follow_up', 'closed')",
    )


def downgrade() -> None:
    op.drop_constraint("ck_outreach_status", "outreach", type_="check")
    op.create_check_constraint(
        "ck_outreach_status",
        "outreach",
        "status IN ('drafted', 'test_sent', 'sent', 'replied', 'follow_up', 'archived')",
    )
    op.drop_index("ix_outreach_events_created_at", table_name="outreach_events")
    op.drop_index("ix_outreach_events_outreach_id", table_name="outreach_events")
    op.drop_table("outreach_events")
