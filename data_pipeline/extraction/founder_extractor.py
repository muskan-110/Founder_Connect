"""Deterministic founder evidence records for approved public official profiles."""

from datetime import datetime, timezone

from ..models.founder import DiscoveredFounder
from ..models.source import SourceRecord


OFFICIAL_FOUNDERS: dict[str, list[tuple[str, str, str, str]]] = {}


def extract_founders(startups: list) -> list[DiscoveredFounder]:
    now = datetime.now(timezone.utc)
    result = []
    for startup in startups:
        for name, designation, source_url, evidence in OFFICIAL_FOUNDERS.get(startup.name, []):
            result.append(DiscoveredFounder(
                full_name=name,
                designation=designation,
                startup_name=startup.name,
                source_url=source_url,
                evidence_snippet=evidence,
                accessed_at=now,
                confidence_score=75.0,
                sources=[SourceRecord(
                    source_url=source_url,
                    source_type="Official company website",
                    entity_type="founder",
                    information_found=f"{name}: {designation}",
                    evidence_snippet=evidence,
                    accessed_at=now,
                    extraction_method="deterministic-official-profile",
                )],
            ))
    return result
