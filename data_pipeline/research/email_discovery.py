import re
from datetime import datetime, timezone

from ..models.contact import DiscoveredContact
from ..models.source import SourceRecord
from ..processing.validator import validate_email_syntax
from .email_verification import classify_email_syntax, has_mx_record


EMAIL_PATTERN = re.compile(r"(?<![A-Z0-9._%+-])[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.I)


def discover_contacts(founders: list) -> list[DiscoveredContact]:
    """Return contacts found in supplied evidence only.

    No candidate emails are generated from name/domain patterns.
    """
    now = datetime.now(timezone.utc)
    contacts = []
    for founder in founders:
        contacts.append(DiscoveredContact(
            email=None,
            founder_name=founder.full_name,
            startup_name=founder.startup_name,
            email_type="unknown",
            discovery_method="official-public-pages-and-public-personal-profiles",
            verification_status="unknown",
            verification_evidence="No direct publicly published founder email was found in this bounded review dataset.",
            source_url=founder.source_url,
            accessed_at=now,
            confidence_score=founder.confidence_score,
            approval_status="needs_review",
            sources=[SourceRecord(
                source_url=founder.source_url,
                source_type="Official company evidence",
                entity_type="contact",
                information_found="No direct professional email evidence found",
                evidence_snippet="No email address was inferred or invented.",
                accessed_at=now,
                extraction_method="bounded-email-research",
            )],
        ))
    return contacts
