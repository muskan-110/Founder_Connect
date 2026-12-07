"""Startup data model."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, Index, Integer, Numeric, String, Text, event, func
from sqlalchemy.dialects.postgresql import ARRAY, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database import Base


class Startup(Base):
    __tablename__ = "startups"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    website: Mapped[str | None] = mapped_column(Text)
    domain: Mapped[str | None] = mapped_column(Text)
    domain_normalized: Mapped[str | None] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text)
    industry: Mapped[str | None] = mapped_column(String(255))
    location: Mapped[str | None] = mapped_column(String(255))
    stage: Mapped[str | None] = mapped_column(String(100))
    startup_stage: Mapped[str | None] = mapped_column(String(100))
    company_category: Mapped[str | None] = mapped_column(String(100))
    operating_status: Mapped[str | None] = mapped_column(String(100))
    india_origin_status: Mapped[str | None] = mapped_column(String(100))
    country_origin: Mapped[str | None] = mapped_column(String(100))
    founding_year: Mapped[int | None] = mapped_column(Integer)
    latest_funding_stage: Mapped[str | None] = mapped_column(String(100))
    research_disposition: Mapped[str | None] = mapped_column(String(50))
    research_stage: Mapped[str | None] = mapped_column(String(100))
    research_category: Mapped[str | None] = mapped_column(String(100))
    research_operating_status: Mapped[str | None] = mapped_column(String(100))
    research_india_origin_status: Mapped[str | None] = mapped_column(String(100))
    company_identity_confidence: Mapped[float | None] = mapped_column(Numeric(5, 2))
    operating_status_confidence: Mapped[float | None] = mapped_column(Numeric(5, 2))
    startup_stage_confidence: Mapped[float | None] = mapped_column(Numeric(5, 2))
    founder_identity_confidence: Mapped[float | None] = mapped_column(Numeric(5, 2))
    contact_evidence_confidence: Mapped[float | None] = mapped_column(Numeric(5, 2))
    tech_stack: Mapped[list[str] | None] = mapped_column(ARRAY(String(255)))
    careers_url: Mapped[str | None] = mapped_column(Text)
    source_url: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    startup_founders: Mapped[list["StartupFounder"]] = relationship(back_populates="startup", cascade="all, delete-orphan")
    sources: Mapped[list["Source"]] = relationship(back_populates="startup")

    __table_args__ = (
        Index("ix_startups_domain_normalized", "domain_normalized", unique=True),
        Index("ix_startups_name", "name"),
        Index("ix_startups_industry", "industry"),
        Index("ix_startups_startup_stage", "startup_stage"),
        Index("ix_startups_company_category", "company_category"),
        CheckConstraint("domain_normalized IS NULL OR domain_normalized = lower(btrim(domain_normalized))", name="ck_startups_normalized_domain"),
        CheckConstraint(
            "startup_stage IS NULL OR startup_stage IN ('pre_seed', 'seed', 'series_a', 'series_b', 'needs_review', 'scale_up')",
            name="ck_startups_startup_stage",
        ),
        CheckConstraint(
            "company_category IS NULL OR company_category IN ('early_stage_startup', 'emerging_technology', 'scale_up', 'needs_review')",
            name="ck_startups_company_category",
        ),
        CheckConstraint(
            "operating_status IS NULL OR operating_status IN ('confirmed_operating', 'not_operating', 'needs_review')",
            name="ck_startups_operating_status",
        ),
        CheckConstraint(
            "india_origin_status IS NULL OR india_origin_status IN ('confirmed', 'not_confirmed', 'needs_review')",
            name="ck_startups_india_origin_status",
        ),
    )


@event.listens_for(Startup, "before_insert")
@event.listens_for(Startup, "before_update")
def normalize_startup_domain(mapper, connection, target: Startup) -> None:
    """Normalize startup domains consistently before persistence."""
    domain = (target.domain or "").strip().lower()
    if domain:
        domain = domain.replace("https://", "", 1).replace("http://", "", 1)
        if domain.startswith("www."):
            domain = domain[4:]
        domain = domain.split("/", 1)[0].split(":", 1)[0]
    target.domain_normalized = domain or None
