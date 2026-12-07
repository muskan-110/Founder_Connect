"""Preserve research disposition, role status, and contact source evidence.

Revision ID: 004_preserve_research_evidence
Revises: 003_add_startup_evidence_fields
"""

from alembic import op
import sqlalchemy as sa


revision = "004_preserve_research_evidence"
down_revision = "003_add_startup_evidence_fields"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("startups", sa.Column("research_disposition", sa.String(50), nullable=True))
    op.add_column("startups", sa.Column("research_stage", sa.String(100), nullable=True))
    op.add_column("startups", sa.Column("research_category", sa.String(100), nullable=True))
    op.add_column("startups", sa.Column("research_operating_status", sa.String(100), nullable=True))
    op.add_column("startups", sa.Column("research_india_origin_status", sa.String(100), nullable=True))
    op.create_index("ix_startups_research_disposition", "startups", ["research_disposition"])


def downgrade() -> None:
    op.drop_index("ix_startups_research_disposition", table_name="startups")
    op.drop_column("startups", "research_india_origin_status")
    op.drop_column("startups", "research_operating_status")
    op.drop_column("startups", "research_category")
    op.drop_column("startups", "research_stage")
    op.drop_column("startups", "research_disposition")
