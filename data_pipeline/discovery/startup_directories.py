"""Permitted public startup directory adapter using official company pages."""

from datetime import datetime, timezone

from ..models.source import SourceRecord
from ..models.startup import DiscoveredStartup
from .base import StartupDiscoveryAdapter


class PublicOfficialPagesAdapter(StartupDiscoveryAdapter):
    """Return a bounded set of emerging Indian candidates requiring evidence review."""

    def discover(self) -> list[DiscoveredStartup]:
        now = datetime.now(timezone.utc)
        records = [
            ("Sarvam AI", "https://www.sarvam.ai/", "sarvam.ai", "AI", "Bangalore, India", "https://www.sarvam.ai/"),
            ("Portkey AI", "https://portkey.ai/", "portkey.ai", "AI infrastructure", "Bangalore, India", "https://portkey.ai/"),
            ("SigNoz", "https://signoz.io/", "signoz.io", "Developer tools", "Bangalore, India", "https://signoz.io/about-us"),
            ("Devtron", "https://devtron.ai/", "devtron.ai", "Developer tools", "Bangalore, India", "https://devtron.ai/about-us"),
            ("Digantara", "https://digantara.space/", "digantara.space", "Space technology", "Bangalore, India", "https://digantara.space/about"),
            ("Agnikul Cosmos", "https://agnikul.in/", "agnikul.in", "Space technology", "Chennai, India", "https://agnikul.in/about"),
            ("Skyroot Aerospace", "https://skyroot.in/", "skyroot.in", "Space technology", "Hyderabad, India", "https://skyroot.in/about"),
            ("GalaxEye", "https://www.galaxeye.in/", "galaxeye.in", "Earth observation", "Bangalore, India", "https://www.galaxeye.in/about"),
            ("Hypergro", "https://hypergro.ai/", "hypergro.ai", "Marketing AI", "Bangalore, India", "https://hypergro.ai/"),
            ("FamPay", "https://fampay.in/", "fampay.in", "Fintech", "Bangalore, India", "https://fampay.in/about"),
            ("Airblack", "https://www.airblack.com/", "airblack.com", "Edtech", "Gurugram, India", "https://www.airblack.com/about"),
            ("Dukaan", "https://mydukaan.io/", "mydukaan.io", "E-commerce software", "Bangalore, India", "https://mydukaan.io/about"),
            ("BharatX", "https://www.bharatx.tech/", "bharatx.tech", "Fintech", "Bangalore, India", "https://www.bharatx.tech/"),
            ("Zuddl", "https://www.zuddl.com/", "zuddl.com", "Event technology", "Bangalore, India", "https://www.zuddl.com/about"),
            ("Prodigal", "https://www.prodigaltech.com/", "prodigaltech.com", "Financial operations AI", "Bangalore, India", "https://www.prodigaltech.com/about"),
            ("Bimaplan", "https://www.bimaplan.com/", "bimaplan.com", "Insurtech", "Gurugram, India", "https://www.bimaplan.com/"),
            ("Eka Care", "https://ekacare.com/", "ekacare.com", "Health technology", "Bangalore, India", "https://ekacare.com/about"),
            ("Kopra", "https://www.kopra.ai/", "kopra.ai", "Climate technology", "India", "https://www.kopra.ai/"),
        ]
        return [
            DiscoveredStartup(
                name=name,
                website=website,
                domain=domain,
                industry=industry,
                location=location,
                source_url=source_url,
                discovery_source="Official public company page",
                accessed_at=now,
                startup_stage="needs_review",
                company_category="early_stage_startup",
                approval_status="needs_review",
                confidence_score=55.0,
                sources=[SourceRecord(
                    source_url=source_url,
                    source_type="Official company website",
                    entity_type="startup",
                    information_found=f"Official public company page for {name}",
                    evidence_snippet="Official company website identified for public discovery.",
                    accessed_at=now,
                    extraction_method="official-page-curated-adapter",
                )],
            )
            for name, website, domain, industry, location, source_url in records
        ]
