# FounderConnect Data Pipeline

The data pipeline is separate from the FastAPI application. It discovers bounded public startup evidence, extracts founders deterministically, researches direct public email evidence, creates a human-review dataset, and imports only approved records into the existing database.

## Architecture

```text
discovery -> extraction -> research -> processing -> review -> database import
```

Raw website output is stored under `data/raw`. Processed review records are stored under `data/processed/records.json`. Review exports are stored under `data/approved`. Rejections remain visible in the review JSON. Import reports are under `data/reports`.

## Sources

The adapter uses identifiable official public company pages and public ecosystem/accelerator references. It does not scrape LinkedIn or bypass access controls. Optional API and AI adapters must use permitted sources and environment credentials.

The primary pipeline now contains 18 emerging or uncertain Indian startup candidates. Unsupported funding-stage claims remain `needs_review`. Publicly listed, large established, and mature companies are preserved under `data/historical/` rather than used as the primary dataset.

## Commands

```powershell
cd C:\Users\Muskan\OneDrive\Desktop\Proofr_assignment
python -m data_pipeline.main discover
python -m data_pipeline.main extract
python -m data_pipeline.main research-emails
python -m data_pipeline.main review
python -m data_pipeline.main approve startups 0
python -m data_pipeline.main reject founders 0
python -m data_pipeline.main import-approved
python -m data_pipeline.main report
python -m data_pipeline.main --help
```

## Researched dataset merge

Place a separate researched JSON at `data/raw/founderconnect_researched_dataset.json`. Generate merge review files without changing `data/processed/records.json`:

```powershell
python -m data_pipeline.main ingest-researched
```

The command writes:

- `data/approved/researched_merge_review.json`
- `data/approved/researched_merge_review.csv`

It does not approve records and does not write to Supabase. Startup records marked `reviewed_excluded` or `acquired` remain outside active founder matching and are skipped by the importer.

Review individual entries before approving them. Use `--researched` to update the separate researched review file without changing the primary processed records:

```powershell
python -m data_pipeline.main approve startups 0 --researched
python -m data_pipeline.main approve founders 0 --researched
python -m data_pipeline.main approve contacts 0 --researched
```

`import-approved` reads both the primary processed records and the researched merge review. It imports only entries whose `approval_status` is explicitly `approved`; it never approves records automatically.

Research-only values such as `growth_stage_startup`, `acquired`, `pre_series_a`, and `not_indian_origin` are retained in `research_*` metadata fields. Operational startup stage, category, operating status, and India-origin fields remain constrained to existing supported values.

## Email discovery

The pipeline extracts only explicitly published email addresses found in supplied public page text. It never guesses first-name or role-based addresses. Candidates must remain `unverified`; only a documented provider or direct evidence can justify `verified`.

Syntax validation and MX checks are used only as supporting checks. They do not prove that a specific address belongs to a person.

## Confidence and approval

Startup, founder, and email confidence scores are transparent additive scores. They are separate from verification status. Every extracted fact retains source URL, source type, evidence text, access time, and extraction method.

All records begin as `needs_review`. Only `approved` records enter the database.

## Import

The importer reuses the Phase 1 SQLAlchemy models and Phase 2 database configuration. It performs startup, founder, relationship, contact, and source upserts transactionally. Re-running it does not duplicate existing startup domains, founders linked to the same startup, contacts, or exact evidence sources.

Use a server-side `DATABASE_URL` only. Do not expose the database credential or Supabase service key to the frontend.

## Environment

See `.env.example`. `DATABASE_URL` is required for imports. OpenRouter variables are optional.
