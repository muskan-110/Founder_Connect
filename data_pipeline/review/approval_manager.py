import json
from pathlib import Path
from typing import Literal


ApprovalStatus = Literal["needs_review", "approved", "rejected"]



def set_status(
    path: Path,
    record_type: str,
    index: int,
    status: ApprovalStatus,
) -> dict:
    records = json.loads(path.read_text(encoding="utf-8"))

    if record_type not in ("startups", "founders", "contacts"):
        raise ValueError(f"Unknown record type: {record_type}")

    if status not in ("needs_review", "approved", "rejected"):
        raise ValueError(f"Invalid approval status: {status}")

    if index < 0 or index >= len(records[record_type]):
        raise IndexError("Record index is outside the review dataset")

    item = records[record_type][index]

    if status == "approved":
        if record_type == "startups":
            if item.get("research_disposition") == "reviewed_excluded":
                raise ValueError("Cannot approve an explicitly excluded startup")

            if item.get("research_operating_status") != "confirmed_operating":
                raise ValueError("Startup operating status is not confirmed")

            if item.get("research_india_origin_status") != "confirmed":
                raise ValueError("Startup Indian origin is not confirmed")

        elif record_type == "founders":
            if item.get("role_status") != "current" or item.get("is_current") is not True:
                raise ValueError("Cannot approve a founder without a confirmed current role")

            startup_name = (item.get("startup_name") or "").casefold()
            approved_startups = {
                (s.get("name") or "").casefold()
                for s in records.get("startups", [])
                if s.get("approval_status") == "approved"
            }

            if startup_name not in approved_startups:
                raise ValueError("Approve the associated startup first")

        elif record_type == "contacts":
            if item.get("verification_status") != "verified":
                raise ValueError("Cannot approve an unverified contact")

            startup_name = (item.get("startup_name") or "").casefold()
            founder_name = (item.get("founder_name") or "").casefold()

            approved_startups = {
                (s.get("name") or "").casefold()
                for s in records.get("startups", [])
                if s.get("approval_status") == "approved"
            }

            approved_founders = {
                (
                    (f.get("startup_name") or "").casefold(),
                    (f.get("full_name") or "").casefold(),
                )
                for f in records.get("founders", [])
                if f.get("approval_status") == "approved"
            }

            if startup_name not in approved_startups:
                raise ValueError("Approve the associated startup first")

            if (startup_name, founder_name) not in approved_founders:
                raise ValueError("Approve the associated founder first")

    item["approval_status"] = status

    path.write_text(
        json.dumps(records, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    return records
