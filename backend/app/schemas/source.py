from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class SourceCreate(BaseModel):
    startup_id: UUID | None = None
    founder_id: UUID | None = None
    founder_contact_id: UUID | None = None
    source_url: str = Field(min_length=1, max_length=2048)
    source_type: str | None = Field(default=None, max_length=100)
    information_found: str | None = None
    accessed_at: datetime | None = None


class SourceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    startup_id: UUID | None = None
    founder_id: UUID | None = None
    founder_contact_id: UUID | None = None
    source_url: str
    source_type: str | None = None
    information_found: str | None = None
    accessed_at: datetime
    created_at: datetime
