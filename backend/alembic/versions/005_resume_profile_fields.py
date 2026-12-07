"""Add structured resume and private storage fields to user profiles.

Revision ID: 005_resume_profile_fields
Revises: 004_preserve_research_evidence
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "005_resume_profile_fields"
down_revision = "004_preserve_research_evidence"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("user_profiles", sa.Column("university", sa.String(255), nullable=True))
    op.add_column("user_profiles", sa.Column("projects", postgresql.JSONB(), nullable=True))
    op.add_column("user_profiles", sa.Column("certifications", postgresql.ARRAY(sa.String(255)), nullable=True))
    op.add_column("user_profiles", sa.Column("resume_storage_path", sa.Text(), nullable=True))
    op.add_column("user_profiles", sa.Column("resume_original_filename", sa.String(255), nullable=True))
    op.add_column("user_profiles", sa.Column("resume_mime_type", sa.String(100), nullable=True))
    op.add_column("user_profiles", sa.Column("resume_size_bytes", sa.Integer(), nullable=True))
    op.create_check_constraint(
        "ck_user_profiles_resume_size",
        "user_profiles",
        "resume_size_bytes IS NULL OR resume_size_bytes BETWEEN 1 AND 5242880",
    )


def downgrade() -> None:
    op.drop_constraint("ck_user_profiles_resume_size", "user_profiles", type_="check")
    op.drop_column("user_profiles", "resume_size_bytes")
    op.drop_column("user_profiles", "resume_mime_type")
    op.drop_column("user_profiles", "resume_original_filename")
    op.drop_column("user_profiles", "resume_storage_path")
    op.drop_column("user_profiles", "certifications")
    op.drop_column("user_profiles", "projects")
    op.drop_column("user_profiles", "university")
