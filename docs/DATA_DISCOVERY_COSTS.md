# Data Discovery Cost Estimate

This estimate is not a vendor quote. Confirm current pricing before purchasing services.

## 1,000-founder research estimate

| Cost area | Default approach | Estimated cost |
|---|---|---|
| Public directories | Official pages and public documents | Free; infrastructure only |
| API directories | Optional; limits depend on provider | $0 free tier or paid plan, requires verification |
| Website extraction | Requests and BeautifulSoup, cached | Free; compute and bandwidth |
| Playwright | Optional only for permitted dynamic pages | Infrastructure compute |
| OpenRouter AI | Optional structured extraction only | Model-dependent; requires current OpenRouter pricing |
| Email verification | Optional provider | Per-check, provider pricing varies |
| Infrastructure | Small backend worker and storage | Small fixed monthly cost |
| Human review | Startup/founder/contact evidence review | 5-15 minutes per uncertain founder, highly variable |

## Cost reduction

- Cache crawled pages and source responses.
- Reuse startup/domain discovery by normalized domain.
- Extract deterministic facts before AI.
- Crawl only relevant pages.
- Batch optional AI calls.
- Deduplicate founders and exact evidence URLs.
- Perform human review only for uncertain or high-impact records.
- Never run paid verification providers for unknown or synthetic addresses.
- Classify stages only after reading supporting official or ecosystem evidence; this reduces expensive manual reclassification.
- Keep mature-company and scale-up data in a separate archive to avoid repeatedly crawling and re-researching them.

## Scalability

The pipeline can scale to 1,000 founders by adding persistent source adapters, resumable stage checkpoints, bounded workers, per-domain rate limits, and human-review queues. Existing normalized domains, LinkedIn URLs, composite relationships, and source foreign keys provide database-level deduplication boundaries.
