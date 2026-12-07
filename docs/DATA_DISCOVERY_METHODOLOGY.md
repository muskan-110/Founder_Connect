# Data Discovery Methodology

## 1. Approach

FounderConnect uses a bounded, evidence-first pipeline. Official public company pages are preferred. Website crawling is limited and identifies only relevant about, team, leadership, founder, company, contact, and careers pages.

## 2. Data sourcing

The initial source adapter uses official public company pages for a small set of Indian startups. It records source URLs and access timestamps. It does not scrape LinkedIn or bypass anti-bot systems.

The primary Phase 3 dataset is now selected for independent operating product companies and emerging technology businesses. Candidates are sourced from official company pages and public ecosystem/accelerator profiles where available. The previous 12 mature-company records remain archived as historical/scale-up research and are not used for the primary early-stage dataset.

Stage labels are evidence-driven: `pre_seed`, `seed`, `series_a`, `series_b`, or `needs_review`. No candidate is classified as early-stage solely because it is not publicly listed or lacks mature-company indicators. Publicly listed companies and large established corporations are excluded from primary discovery.

## 3. Email-finding method

Only direct published email addresses are accepted. The pipeline supports syntax checks, MX-domain checks, and optional provider verification, but never sends mail to founders. A pattern-derived address is never created.

## 4. Matching and personalisation

Founder matching is planned for Phase 4 and remains unimplemented. Phase 5 will use approved founder evidence for personalized outreach. This methodology does not claim those capabilities are currently implemented.

## 5. Tools and AI used

Python, Pydantic, Requests, BeautifulSoup, DNSPython, SQLAlchemy, Supabase, and optional OpenRouter structured extraction are used. Deterministic extraction runs before optional AI.

## 6. Tech stack and architecture

The pipeline is separate from FastAPI and writes reviewable JSON/CSV before importing approved records through SQLAlchemy transactions.

## 7. Costs

Public official pages and the deterministic pipeline are free aside from infrastructure. OpenRouter pricing is model-dependent and must be confirmed. Email-verification provider pricing varies and should be confirmed before use. Human evidence review is the largest likely cost.

## 8. Limitations and trade-offs

The initial dataset is intentionally small and founder identity or professional email availability may remain unknown. Website terms and robots.txt must be checked for each new source. Syntax and MX checks do not prove mailbox ownership.

Founder names are not imported from unsupported historical assumptions. If current founder identity or a current role cannot be verified from an official public source or credible public profile, the candidate remains `needs_review` with no fabricated founder record.

## Evidence-quality update

The existing 18-record review dataset is enriched with separate confidence dimensions:

- Company identity.
- Operating status.
- Startup-stage evidence.
- Founder identity.
- Contact evidence.

An official website proves only that a site or page was found. It does not independently prove operating status, funding stage, company origin, or current founder roles. Current evidence for each record is preserved with source URL, evidence snippet, extraction method, and 2026-12-06 access date.

Mature-company records remain separate from the primary dataset. No record is imported into Supabase until review and approval.

## Researched-dataset merge

Manually researched company, founder, and contact information is merged through a dedicated adapter. The adapter preserves contact verification status and method, source name and URL, and founder association. `verified_at` remains nullable and is never inferred.

Acquired or `reviewed_excluded` companies receive a separate research disposition and do not enter active founder matching or approved database imports.

Research-only classifications are preserved separately from operational fields. The importer and public discovery APIs exclude acquired, reviewed-excluded, and non-Indian-origin candidates. Former, historical, and unconfirmed founder roles are not exposed as active recommendations.

## 9. Beyond product

Scaling requires source-specific adapters, persistent crawl caches, domain-level deduplication, bounded API/AI batch processing, and reviewer sampling. Matching and outreach remain future phases.
