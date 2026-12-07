import csv
import json
from pathlib import Path


def export_review_json(records: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")


def export_review_csv(records: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for record_type in ("startups", "founders", "contacts"):
        for index, record in enumerate(records.get(record_type, [])):
            rows.append({
                "record_type": record_type,
                "index": index,
                "name": record.get("name") or record.get("full_name") or record.get("founder_name") or "",
                "startup_name": record.get("startup_name") or record.get("name") or "",
                "status": record.get("approval_status", "needs_review"),
                "confidence": record.get("confidence_score", 0),
                "source_url": record.get("source_url") or "",
                "evidence": (
                    record.get("evidence_snippet")
                    or record.get("information_found")
                    or record.get("verification_evidence")
                    or ((record.get("sources") or [{}])[0].get("evidence_snippet") or "")
                ),
                "verification_status": record.get("verification_status") or "",
                "operating_status": record.get("operating_status") or "needs_review",
                "india_origin_status": record.get("india_origin_status") or "needs_review",
                "country_origin": record.get("country_origin") or "",
                "founding_year": record.get("founding_year") or "",
                "latest_funding_stage": record.get("latest_funding_stage") or "",
                "company_identity_confidence": record.get("company_identity_confidence") or 0,
                "operating_status_confidence": record.get("operating_status_confidence") or 0,
                "startup_stage_confidence": record.get("startup_stage_confidence") or 0,
                "founder_identity_confidence": record.get("founder_identity_confidence") or 0,
                "contact_evidence_confidence": record.get("contact_evidence_confidence") or 0,
                "founders": json.dumps(record.get("founders") or [], ensure_ascii=False),
                "research_disposition": record.get("research_disposition") or "",
                "research_stage": record.get("research_stage") or "",
                "research_category": record.get("research_category") or "",
                "founder_role_status": record.get("role_status") or record.get("status") or "",
                "founder_is_current": record.get("is_current") if "is_current" in record else "",
                "contact_source_name": record.get("source_name") or "",
            })
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
