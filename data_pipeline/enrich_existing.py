"""Conservatively enrich the existing 18 startup records from verified public evidence."""

import json
from datetime import datetime, timezone
from pathlib import Path

from .processing.confidence_scorer import evidence_confidences


PIPELINE_DIR = Path(__file__).resolve().parent
PROCESSED = PIPELINE_DIR / "data" / "processed" / "records.json"
REVIEW_JSON = PIPELINE_DIR / "data" / "approved" / "review.json"
REVIEW_CSV = PIPELINE_DIR / "data" / "approved" / "review.csv"
LAST_ACCESSED = datetime(2026, 12, 6, tzinfo=timezone.utc)


def source(url: str, source_type: str, information: str, snippet: str) -> dict:
    return {
        "source_url": url,
        "source_type": source_type,
        "entity_type": "startup",
        "information_found": information,
        "evidence_snippet": snippet,
        "accessed_at": LAST_ACCESSED.isoformat(),
        "extraction_method": "manual-public-evidence-review",
    }


def enrich() -> dict:
    records = json.loads(PROCESSED.read_text(encoding="utf-8"))
    evidence = {
        "Sarvam AI": (
            "Official page describes 'AI for all from India' and lists active Indian enterprise customers.",
            "confirmed_operating", "confirmed", None, "needs_review", None, [],
            "https://www.sarvam.ai/",
        ),
        "Portkey AI": (
            "Official page is live but now presents Portkey as Prisma AIRS AI Gateway under Palo Alto Networks.",
            "needs_review", "needs_review", None, "needs_review", None, [],
            "https://portkey.ai/",
        ),
        "SigNoz": (
            "Official homepage describes an active SigNoz Cloud observability product.",
            "confirmed_operating", "needs_review", None, "needs_review", None, [],
            "https://signoz.io/",
        ),
        "Devtron": (
            "Official homepage describes an active AI-native Kubernetes platform.",
            "confirmed_operating", "needs_review", None, "needs_review", None, [],
            "https://devtron.ai/",
        ),
        "Digantara": (
            "Official candidate hostname did not return usable content during review.",
            "needs_review", "needs_review", None, "needs_review", None, [],
            "https://digantara.space/",
        ),
        "Agnikul Cosmos": (
            "Official page advertises active launch vehicles and mobile launchpad products; page identifies Chennai operations.",
            "confirmed_operating", "confirmed", None, "needs_review", None, [],
            "https://agnikul.in/",
        ),
        "Skyroot Aerospace": (
            "Official homepage describes Vikram launch vehicles and a 2026 first-orbit mission.",
            "confirmed_operating", "confirmed", None, "needs_review", None, [],
            "https://www.skyroot.in/",
        ),
        "GalaxEye": (
            "Official hostname redirects to a lander page; operating status could not be established.",
            "needs_review", "needs_review", None, "needs_review", None, [],
            "https://www.galaxeye.in/",
        ),
        "Hypergro": (
            "Official homepage says Hypergro participates in Google's India top-20 AI startup accelerator.",
            "confirmed_operating", "confirmed", None, "needs_review", None, [],
            "https://hypergro.ai/",
        ),
        "FamPay": (
            "Official renamed product page identifies FamApp by Trio, formerly FamPay, and a Bengaluru address.",
            "confirmed_operating", "confirmed", None, "needs_review", None, [],
            "https://www.famapp.in/about/",
        ),
        "Airblack": (
            "Official about page describes an active skilling brand and investor-backed team.",
            "confirmed_operating", "confirmed", None, "needs_review", None, [],
            "https://www.airblack.com/about",
        ),
        "Dukaan": (
            "Official about page says 'Building since 2020' and identifies founders Suumit Shah and Subhash Choudhary.",
            "confirmed_operating", "confirmed", 2020, "needs_review", None,
            [
                {"name": "Suumit Shah", "role": "Founder & CEO", "status": "current", "source_url": "https://mydukaan.io/about"},
                {"name": "Subhash Choudhary", "role": "Co-founder & CTO", "status": "current", "source_url": "https://mydukaan.io/about"},
            ],
            "https://mydukaan.io/about",
        ),
        "BharatX": (
            "Official homepage describes live BNPL products and 550+ consumer brands.",
            "confirmed_operating", "needs_review", None, "needs_review", None, [],
            "https://bharatx.tech/",
        ),
        "Zuddl": (
            "Official about page names co-founders and reports a 2022 USD 13.35M Series A.",
            "confirmed_operating", "needs_review", 2020, "series_a", "series_a",
            [
                {"name": "Bharath Varma", "role": "CEO and co-founder", "status": "current_or_unconfirmed", "source_url": "https://www.zuddl.com/about"},
                {"name": "Vedha Sayyaparaju", "role": "CTO and co-founder", "status": "current_or_unconfirmed", "source_url": "https://www.zuddl.com/about"},
            ],
            "https://www.zuddl.com/about",
        ),
        "Prodigal": (
            "Candidate about URL returned 404 during review.",
            "needs_review", "needs_review", None, "needs_review", None, [],
            "https://www.prodigaltech.com/",
        ),
        "Bimaplan": (
            "The recorded domain currently appears for sale, not as a verified company website.",
            "needs_review", "needs_review", None, "needs_review", None, [],
            "https://www.bimaplan.com/",
        ),
        "Eka Care": (
            "Recorded about URL redirected to a generic lander and did not verify an operating company page.",
            "needs_review", "needs_review", None, "needs_review", None, [],
            "https://ekacare.com/about",
        ),
        "Kopra": (
            "Recorded hostname did not resolve during review.",
            "needs_review", "needs_review", None, "needs_review", None, [],
            "https://www.kopra.ai/",
        ),
    }

    for item in records["startups"]:
        name = item["name"]
        if name not in evidence:
            continue
        snippet, operating, india_status, founding_year, stage, latest_stage, founders, url = evidence[name]
        item["description"] = item["description"] or snippet
        item["operating_status"] = operating
        item["india_origin_status"] = india_status
        item["country_origin"] = "India" if india_status == "confirmed" else None
        item["founding_year"] = founding_year
        item["startup_stage"] = stage
        item["latest_funding_stage"] = latest_stage
        item["founders"] = founders
        confirmed_startups = {
            "Sarvam AI",
            "SigNoz",
            "Devtron",
            "Agnikul Cosmos",
            "Skyroot Aerospace",
            "Hypergro",
            "FamPay",
            "Airblack",
            "Dukaan",
            "BharatX",
            "Zuddl",
        }
        item["company_category"] = "early_stage_startup" if name in confirmed_startups else "needs_review"
        item["approval_status"] = "needs_review"
        scores = evidence_confidences(
            identity_source=True,
            operating_source=operating != "needs_review",
            stage_source=latest_stage is not None,
            founder_source=bool(founders),
            contact_source=False,
        )
        item.update(scores)
        item["confidence_score"] = round(
            sum(scores.values()) / len(scores),
            2,
        )
        item["sources"] = [source(
            url,
            "Official company website" if "Official" in snippet or "official" in snippet else "Public evidence check",
            snippet,
            snippet,
        )]

    records["founders"] = []
    records["contacts"] = []
    PROCESSED.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
    REVIEW_JSON.parent.mkdir(parents=True, exist_ok=True)
    REVIEW_JSON.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
    return records


if __name__ == "__main__":
    result = enrich()
    print(json.dumps({
        "companies": len(result["startups"]),
        "operating_confirmed": sum(r["operating_status"] == "confirmed_operating" for r in result["startups"]),
        "india_confirmed": sum(r["india_origin_status"] == "confirmed" for r in result["startups"]),
        "series_a_b_confirmed": sum(r["latest_funding_stage"] in {"series_a", "series_b"} for r in result["startups"]),
    }, indent=2))
