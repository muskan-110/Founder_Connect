"""Add separate startup evidence and confidence fields.

Revision ID: 003_add_startup_evidence_fields
Revises: 002_add_startup_classification
"""

from alembic import op
import sqlalchemy as sa


revision = "003_add_startup_evidence_fields"
down_revision = "002_add_startup_classification"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("startups", sa.Column("operating_status", sa.String(100), nullable=True))
    op.add_column("startups", sa.Column("india_origin_status", sa.String(100), nullable=True))
    op.add_column("startups", sa.Column("country_origin", sa.String(100), nullable=True))
    op.add_column("startups", sa.Column("founding_year", sa.Integer(), nullable=True))
    op.add_column("startups", sa.Column("latest_funding_stage", sa.String(100), nullable=True))
    op.add_column("startups", sa.Column("company_identity_confidence", sa.Numeric(5, 2), nullable=True))
    op.add_column("startups", sa.Column("operating_status_confidence", sa.Numeric(5, 2), nullable=True))
    op.add_column("startups", sa.Column("startup_stage_confidence", sa.Numeric(5, 2), nullable=True))
    op.add_column("startups", sa.Column("founder_identity_confidence", sa.Numeric(5, 2), nullable=True))
    op.add_column("startups", sa.Column("contact_evidence_confidence", sa.Numeric(5, 2), nullable=True))
    op.create_check_constraint(
        "ck_startups_operating_status",
        "startups",
        "operating_status IS NULL OR operating_status IN ('confirmed_operating', 'not_operating', 'needs_review')",
    )
    op.create_check_constraint(
        "ck_startups_india_origin_status",
        "startups",
        "india_origin_status IS NULL OR india_origin_status IN ('confirmed', 'not_confirmed', 'needs_review')",
    )


def downgrade() -> None:
    op.drop_constraint("ck_startups_india_origin_status", "startups", type_="check")
    op.drop_constraint("ck_startups_operating_status", "startups", type_="check")
    for column in (
        "contact_evidence_confidence",
        "founder_identity_confidence",
        "startup_stage_confidence",
        "operating_status_confidence",
        "company_identity_confidence",
        "latest_funding_stage",
        "founding_year",
        "country_origin",
        "india_origin_status",
        "operating_status",
    ):
        op.drop_column("startups", column)
