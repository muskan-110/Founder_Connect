from datetime import datetime, timezone
from pydantic import BaseModel, Field


class SourceRecord(BaseModel):
    source_url: str
    source_type: str
    entity_type: str
    information_found: str
    evidence_snippet: str = ""
    accessed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    extraction_method: str
