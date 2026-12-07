"""Command-line entry point for FounderConnect data discovery."""

import argparse
import json
from pathlib import Path

from .discovery.startup_directories import PublicOfficialPagesAdapter
from .extraction.founder_extractor import extract_founders
from .extraction.website_crawler import WebsiteCrawler
from .processing.deduplicator import deduplicate_founders, deduplicate_startups
from .review.approval_manager import set_status
from .review.review_exporter import export_review_csv, export_review_json
from .research.email_discovery import discover_contacts
from .database.supabase_importer import import_approved
from .enrich_existing import enrich
from .processing.researched_dataset_adapter import merge_researched_dataset


PIPELINE_DIR = Path(__file__).resolve().parent
DATA_DIR = PIPELINE_DIR / "data"
PROCESSED = DATA_DIR / "processed" / "records.json"


def load_records() -> dict:
    if not PROCESSED.exists():
        return {"startups": [], "founders": [], "contacts": []}
    return json.loads(PROCESSED.read_text(encoding="utf-8"))


def save_records(records: dict) -> None:
    PROCESSED.parent.mkdir(parents=True, exist_ok=True)
    PROCESSED.write_text(
        json.dumps(records, indent=2, ensure_ascii=False, default=lambda value: value.isoformat()),
        encoding="utf-8",
    )


def model_dump_records(items: list) -> list[dict]:
    return [item.model_dump(mode="json") for item in items]


def discover() -> dict:
    startups = PublicOfficialPagesAdapter().discover()
    startups, duplicates = deduplicate_startups(startups)
    records = load_records()
    records["startups"] = model_dump_records(startups)
    save_records(records)
    print(f"Discovered {len(startups)} startup records; {len(duplicates)} duplicates removed.")
    return records


def extract() -> dict:
    records = load_records()
    if not records["startups"]:
        records = discover()
    raw_items = []
    crawler = WebsiteCrawler()
    for startup in records["startups"]:
        raw_items.extend(crawler.crawl(startup["website"]))
    raw_path = DATA_DIR / "raw" / "website_pages.json"
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    raw_path.write_text(json.dumps(raw_items, indent=2), encoding="utf-8")
    startup_objects = PublicOfficialPagesAdapter().discover()
    founders = extract_founders(startup_objects)
    founders, duplicates = deduplicate_founders(founders)
    records["founders"] = model_dump_records(founders)
    records["contacts"] = []
    save_records(records)
    print(f"Extracted {len(founders)} founder records; {len(duplicates)} duplicates removed.")
    return records


def research_emails() -> dict:
    records = load_records()
    if not records["founders"]:
        records["contacts"] = []
        save_records(records)
        print("Recorded 0 contact research attempts because no founder identities were verified.")
        return records
    from types import SimpleNamespace
    founder_objects = [SimpleNamespace(**item) for item in records["founders"]]
    contacts = discover_contacts(founder_objects)
    records["contacts"] = model_dump_records(contacts)
    save_records(records)
    print(f"Recorded {len(contacts)} contact research attempts; no emails were inferred.")
    return records


def review() -> dict:
    records = load_records()
    export_review_json(records, DATA_DIR / "approved" / "review.json")
    export_review_csv(records, DATA_DIR / "approved" / "review.csv")
    print(f"Review files written under {DATA_DIR / 'approved'}")
    return records


def approve(record_type: str, index: int, researched: bool = False) -> dict:
    review_path = DATA_DIR / "approved" / (
        "researched_merge_review.json" if researched else "review.json"
    )
    records = set_status(review_path, record_type, index, "approved")
    if not researched:
        save_records(records)
    return records


def reject(record_type: str, index: int, researched: bool = False) -> dict:
    review_path = DATA_DIR / "approved" / (
        "researched_merge_review.json" if researched else "review.json"
    )
    records = set_status(review_path, record_type, index, "rejected")
    if not researched:
        save_records(records)
    return records


def import_records() -> dict:
    records = load_import_records()
    report = import_approved(records)
    report_path = DATA_DIR / "reports" / "import_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return report


def merge_import_records(primary: dict, researched: dict) -> dict:
    """Combine the primary and separately reviewed records without changing approval states."""
    return {
        **primary,
        **{
            record_type: [
                *primary.get(record_type, []),
                *researched.get(record_type, []),
            ]
            for record_type in ("startups", "founders", "contacts")
        },
    }


def load_import_records() -> dict:
    """Load existing pipeline records and the separate researched review dataset."""
    primary = load_records()
    researched_path = DATA_DIR / "approved" / "researched_merge_review.json"
    if not researched_path.exists():
        return primary
    researched = json.loads(researched_path.read_text(encoding="utf-8"))
    return merge_import_records(primary, researched)


def report() -> dict:
    records = load_records()
    result = {
        "startups": len(records.get("startups", [])),
        "founders": len(records.get("founders", [])),
        "contacts": len(records.get("contacts", [])),
        "approval_counts": {},
    }
    for record_type in ("startups", "founders", "contacts"):
        counts = {}
        for item in records.get(record_type, []):
            status = item.get("approval_status", "needs_review")
            counts[status] = counts.get(status, 0) + 1
        result["approval_counts"][record_type] = counts
    print(json.dumps(result, indent=2))
    return result


def enrich_records() -> dict:
    return enrich()


def ingest_researched() -> dict:
    raw_path = DATA_DIR / "raw" / "founderconnect_researched_dataset.json"
    if not raw_path.exists():
        raise SystemExit(f"Researched dataset not found: {raw_path}")
    existing = load_records()
    incoming = json.loads(raw_path.read_text(encoding="utf-8"))
    merged = merge_researched_dataset(existing, incoming)
    export_review_json(merged, DATA_DIR / "approved" / "researched_merge_review.json")
    export_review_csv(merged, DATA_DIR / "approved" / "researched_merge_review.csv")
    print("Generated separate merge review files; processed/records.json was not changed.")
    print(f"Startups: {len(merged['startups'])}, founders: {len(merged['founders'])}, contacts: {len(merged['contacts'])}")
    return merged


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="FounderConnect public data discovery pipeline")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("discover")
    subparsers.add_parser("extract")
    subparsers.add_parser("research-emails")
    subparsers.add_parser("review")
    approve_parser = subparsers.add_parser("approve")
    approve_parser.add_argument("record_type", choices=("startups", "founders", "contacts"))
    approve_parser.add_argument("index", type=int)
    approve_parser.add_argument(
        "--researched",
        action="store_true",
        help="update researched_merge_review.json instead of the primary review file",
    )
    reject_parser = subparsers.add_parser("reject")
    reject_parser.add_argument("record_type", choices=("startups", "founders", "contacts"))
    reject_parser.add_argument("index", type=int)
    reject_parser.add_argument("--researched", action="store_true")
    subparsers.add_parser("import-approved")
    subparsers.add_parser("report")
    subparsers.add_parser("enrich")
    subparsers.add_parser("ingest-researched")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "discover":
        discover()
    elif args.command == "extract":
        extract()
    elif args.command == "research-emails":
        research_emails()
    elif args.command == "review":
        review()
    elif args.command == "approve":
        approve(args.record_type, args.index, researched=args.researched)
    elif args.command == "reject":
        reject(args.record_type, args.index, researched=args.researched)
    elif args.command == "import-approved":
        import_records()
    elif args.command == "report":
        report()
    elif args.command == "enrich":
        enrich_records()
    elif args.command == "ingest-researched":
        ingest_researched()


if __name__ == "__main__":
    main()
