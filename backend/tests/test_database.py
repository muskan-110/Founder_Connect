"""Configuration and database behavior tests."""

from app.database import check_database_connection, engine
import os
import pytest
from uuid import uuid4


def test_engine_exists() -> None:
    assert engine is not None


def test_database_health_check_handles_default_database() -> None:
    assert isinstance(check_database_connection(), bool)


@pytest.mark.skipif(
    not (os.getenv("TEST_DATABASE_URL") or "").startswith(
        ("postgresql://", "postgresql+psycopg://")
    ),
    reason="isolated PostgreSQL integration database not configured",
)
def test_profile_persistence_across_sessions_in_isolated_database() -> None:
    """Verify structured profile data through separate sessions in an isolated schema."""
    from sqlalchemy import create_engine
    from sqlalchemy.engine import make_url
    from sqlalchemy.orm import sessionmaker

    import app.models
    from app.database import Base
    from app.routes.profiles import create_profile, get_my_profile
    from app.schemas.profile import UserProfileCreate

    url = make_url(os.environ["TEST_DATABASE_URL"])
    if url.drivername in {"postgresql", "postgres"}:
        url = url.set(drivername="postgresql+psycopg")
    test_engine = create_engine(url)
    schema = f"profile_test_{uuid4().hex}"
    connection = test_engine.connect()
    transaction = connection.begin()

    try:
        connection.exec_driver_sql(f'CREATE SCHEMA "{schema}"')
        connection.exec_driver_sql(f'SET LOCAL search_path TO "{schema}"')
        Base.metadata.create_all(connection)
        TestSession = sessionmaker(
            bind=connection,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        )
        auth_user_id = uuid4()
        payload = UserProfileCreate(
            full_name="Test Profile",
            skills=["Python"],
            projects=[{
                "name": "Resume Parser",
                "description": "Extracts structured resume details.",
                "technologies": ["Python", "FastAPI"],
            }],
            experience=[{
                "title": "Engineer",
                "organization": "Example",
                "duration": "2022 - 2024",
                "description": "Built backend services.",
            }],
            certifications=["Python Certificate"],
        )

        with TestSession() as db:
            create_profile(payload, db=db, current_user=auth_user_id)

        with TestSession() as db:
            retrieved = get_my_profile(db=db, current_user=auth_user_id)

        assert retrieved.projects == payload.projects
        assert retrieved.experience == payload.experience
        assert retrieved.certifications == payload.certifications
    finally:
        transaction.rollback()
        connection.close()
        test_engine.dispose()
