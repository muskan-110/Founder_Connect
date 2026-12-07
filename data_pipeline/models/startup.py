from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

from .source import SourceRecord


class DiscoveredStartup(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    website: str
    domain: str
    description: str | None = None
    industry: str | None = None
    location: str | None = None
    stage: str | None = None
    startup_stage: str | None = None
    operating_status: Literal["confirmed_operating", "not_operating", "needs_review"] = "needs_review"
    india_origin_status: Literal["confirmed", "not_confirmed", "needs_review"] = "needs_review"
    founding_year: int | None = Field(default=None, ge=1800, le=2100)
    latest_funding_stage: str | None = None
    founders: list[dict] = Field(default_factory=list)
    country_origin: str | None = None
    company_identity_confidence: float = Field(default=0.0, ge=0.0, le=100.0)
    operating_status_confidence: float = Field(default=0.0, ge=0.0, le=100.0)
    startup_stage_confidence: float = Field(default=0.0, ge=0.0, le=100.0)
    founder_identity_confidence: float = Field(default=0.0, ge=0.0, le=100.0)
    contact_evidence_confidence: float = Field(default=0.0, ge=0.0, le=100.0)
    company_category: str = "needs_review"
    tech_stack: list[str] | None = None
    careers_url: str | None = None
    source_url: str
    discovery_source: str
    accessed_at: datetime
    approval_status: Literal["needs_review", "approved", "rejected"] = "needs_review"
    confidence_score: float = Field(default=0.0, ge=0.0, le=100.0)
    sources: list[SourceRecord] = Field(default_factory=list)
