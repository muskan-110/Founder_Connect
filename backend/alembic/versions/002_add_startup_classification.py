"""Add dedicated startup stage and company category fields.

Revision ID: 002_add_startup_classification
Revises: 001_initial_schema
"""

from alembic import op
import sqlalchemy as sa


revision = "002_add_startup_classification"
down_revision = "001_initial_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("startups", sa.Column("startup_stage", sa.String(100), nullable=True))
    op.add_column("startups", sa.Column("company_category", sa.String(100), nullable=True))
    op.create_index("ix_startups_startup_stage", "startups", ["startup_stage"])
    op.create_index("ix_startups_company_category", "startups", ["company_category"])
    op.create_check_constraint(
        "ck_startups_startup_stage",
        "startups",
        "startup_stage IS NULL OR startup_stage IN ('pre_seed', 'seed', 'series_a', 'series_b', 'needs_review', 'scale_up')",
    )
    op.create_check_constraint(
        "ck_startups_company_category",
        "startups",
        "company_category IS NULL OR company_category IN ('early_stage_startup', 'emerging_technology', 'scale_up', 'needs_review')",
    )


def downgrade() -> None:
    op.drop_constraint("ck_startups_company_category", "startups", type_="check")
    op.drop_constraint("ck_startups_startup_stage", "startups", type_="check")
    op.drop_index("ix_startups_company_category", table_name="startups")
    op.drop_index("ix_startups_startup_stage", table_name="startups")
    op.drop_column("startups", "company_category")
    op.drop_column("startups", "startup_stage")
