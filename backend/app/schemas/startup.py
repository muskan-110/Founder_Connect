from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class StartupBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    website: str | None = Field(default=None, max_length=2048)
    domain: str | None = Field(default=None, max_length=255)
    description: str | None = None
    industry: str | None = Field(default=None, max_length=255)
    location: str | None = Field(default=None, max_length=255)
    stage: str | None = Field(default=None, max_length=100)
    startup_stage: str | None = Field(default=None, max_length=100)
    company_category: str | None = Field(default=None, max_length=100)
    operating_status: str | None = Field(default=None, max_length=100)
    india_origin_status: str | None = Field(default=None, max_length=100)
    country_origin: str | None = Field(default=None, max_length=100)
    founding_year: int | None = Field(default=None, ge=1800, le=2100)
    latest_funding_stage: str | None = Field(default=None, max_length=100)
    research_disposition: str | None = Field(default=None, max_length=50)
    research_stage: str | None = Field(default=None, max_length=100)
    research_category: str | None = Field(default=None, max_length=100)
    research_operating_status: str | None = Field(default=None, max_length=100)
    research_india_origin_status: str | None = Field(default=None, max_length=100)
    company_identity_confidence: float | None = Field(default=None, ge=0, le=100)
    operating_status_confidence: float | None = Field(default=None, ge=0, le=100)
    startup_stage_confidence: float | None = Field(default=None, ge=0, le=100)
    founder_identity_confidence: float | None = Field(default=None, ge=0, le=100)
    contact_evidence_confidence: float | None = Field(default=None, ge=0, le=100)
    tech_stack: list[str] | None = None
    careers_url: str | None = Field(default=None, max_length=2048)
    source_url: str | None = Field(default=None, max_length=2048)

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("name must not be blank")
        return value.strip()


class StartupCreate(StartupBase):
    pass


class StartupUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    website: str | None = Field(default=None, max_length=2048)
    domain: str | None = Field(default=None, max_length=255)
    description: str | None = None
    industry: str | None = Field(default=None, max_length=255)
    location: str | None = Field(default=None, max_length=255)
    stage: str | None = Field(default=None, max_length=100)
    startup_stage: str | None = Field(default=None, max_length=100)
    company_category: str | None = Field(default=None, max_length=100)
    tech_stack: list[str] | None = None
    careers_url: str | None = Field(default=None, max_length=2048)
    source_url: str | None = Field(default=None, max_length=2048)
    research_disposition: str | None = Field(default=None, max_length=50)
    research_stage: str | None = Field(default=None, max_length=100)
    research_category: str | None = Field(default=None, max_length=100)
    research_operating_status: str | None = Field(default=None, max_length=100)
    research_india_origin_status: str | None = Field(default=None, max_length=100)


class StartupResponse(StartupBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    domain_normalized: str | None = None
    created_at: datetime
    updated_at: datetime
