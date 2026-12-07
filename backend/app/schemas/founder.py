from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class FounderBase(BaseModel):
    full_name: str = Field(min_length=1, max_length=255)
    linkedin_url: str | None = Field(default=None, max_length=2048)
    bio: str | None = None
    location: str | None = Field(default=None, max_length=255)


class FounderCreate(FounderBase):
    pass


class FounderUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=255)
    linkedin_url: str | None = Field(default=None, max_length=2048)
    bio: str | None = None
    location: str | None = Field(default=None, max_length=255)


class FounderResponse(FounderBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    linkedin_url_normalized: str | None = None
    created_at: datetime
    updated_at: datetime


class FounderStartupResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    domain_normalized: str | None = None
    industry: str | None = None
    location: str | None = None
