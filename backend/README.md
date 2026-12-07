# FounderConnect Backend

## Setup

```powershell
cd C:\Users\Muskan\OneDrive\Desktop\Proofr_assignment
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
copy backend\.env.example backend\.env
python -m uvicorn app.main:app --app-dir backend --reload
```

Open `http://localhost:8000/health`, `http://localhost:8000/health/db`, and `http://localhost:8000/docs`.

## Configuration

- `DATABASE_URL`: SQLAlchemy PostgreSQL/Supabase connection URL.
- `FRONTEND_URL`: comma-separated allowed CORS origins.
- `APP_ENV`: development, test, or production label.

The application has a SQLite default for local start-up and isolated tests. Supabase PostgreSQL is required for PostgreSQL-specific validation.

## Alembic

Run migrations from the backend directory:

```powershell
cd backend
alembic upgrade head
alembic revision --autogenerate -m "describe_change"
alembic downgrade -1
```

For initial Supabase setup, prefer the reviewed SQL file `database/migrations/001_initial_schema.sql` in the Supabase SQL Editor. Use Alembic for later application-managed schema changes.

## Testing

```powershell
cd C:\Users\Muskan\OneDrive\Desktop\Proofr_assignment
python -m compileall backend
python -m pytest backend/tests -v
```

SQLite tests verify imports, metadata, relationships, configuration, and HTTP behavior. They do not verify PostgreSQL triggers or ARRAY/JSONB constraints.

## Supabase access boundaries

Use `DATABASE_URL` only in the backend environment. FastAPI connects directly with a server-side PostgreSQL role and should perform trusted discovery, contact, source, and admin operations there.

Do not expose a Supabase service-role key or use it in frontend JavaScript. The frontend should use a public Supabase anon key only if it directly needs the explicitly public discovery tables.

## Phase 2 API overview

Public discovery:

- `GET /api/startups`
- `GET /api/startups/{startup_id}`
- `GET /api/founders`
- `GET /api/founders/{founder_id}`
- `GET /api/founders/{founder_id}/sources`

Backend/trusted authenticated writes:

- Startup create, update, and delete
- Founder create, update, and delete
- Founder-startup relationship management
- Protected founder contact CRUD
- Source CRUD

Private authenticated APIs:

- `POST /api/profiles`
- `GET /api/profiles/me`
- `GET /api/profiles/{profile_id}`
- `PUT /api/profiles/{profile_id}`
- `DELETE /api/profiles/{profile_id}`
- `POST /api/outreach`
- `GET /api/outreach`
- `GET /api/outreach/{outreach_id}`
- `PUT /api/outreach/{outreach_id}`
- `DELETE /api/outreach/{outreach_id}`

Send Supabase access tokens as `Authorization: Bearer <token>`. Configure `SUPABASE_URL`, `SUPABASE_JWT_ISSUER`, and `SUPABASE_JWT_AUDIENCE`. The backend prefers Supabase JWKS verification. `SUPABASE_JWT_SECRET` is only for legacy HMAC testing and must remain server-side.

Startup, founder, contact, and source writes require a verified token with `service_role` or `admin` access. Profile and outreach routes use the verified `sub` claim and explicit ownership checks. A privileged database connection does not replace these application authorization checks.

## Resume parsing

Authenticated users can upload a PDF resume through:

```text
POST /api/profiles/resume/upload
```

The endpoint validates filename, MIME type, PDF magic bytes, size, and page count. Extracted text and structured preview fields are returned for review. The profile routes persist the reviewed values and private resume metadata.

```text
GET /api/profiles/me
PUT /api/profiles/{profile_id}
DELETE /api/profiles/resume
```

Resumes are stored outside public frontend/static directories under `RESUME_STORAGE_DIR`, keyed by authenticated user ID. Resume text is private and is not exposed through public startup or founder APIs.

Scanned PDFs, encrypted PDFs, empty PDFs, oversized PDFs, and PDFs with no extractable text return explicit validation errors. Resume parsing uses `pypdf` without paid AI services.

Resume replacements are written to private temporary storage and only persisted in the profile after database commit. The previous file is removed only after a successful replacement. Deletion and stale-path cleanup are confined to the configured resume root.

## Founder matching

Authenticated users can rank eligible founders with:

```text
GET /api/matching/founders?page=1&page_size=20
Authorization: Bearer <Supabase access token>
```

The matcher combines configurable skill, industry-interest, education, experience/project, and text-similarity weights. Missing profile evidence produces low or zero scores. Results include shared evidence and an explanation. Acquired, reviewed-excluded, non-Indian-origin, former, unapproved, and unconfirmed relationships are excluded.

## Personalized email drafts

Authenticated users can generate or request a replacement draft with:

```text
POST /api/outreach/generate
Authorization: Bearer <Supabase access token>
{"founder_id":"<eligible-founder-uuid>","regenerate":false}
```

The endpoint verifies profile ownership and founder eligibility, reuses match evidence, calls OpenRouter only when configured, and otherwise uses a deterministic fallback template. The result is persisted as a `drafted` outreach record. No message is sent and no real founder email is used.

## Outreach workflow

Existing authenticated drafts support list, retrieve, edit, delete, status changes, and history:

```text
GET    /api/outreach
GET    /api/outreach/{outreach_id}
PUT    /api/outreach/{outreach_id}
DELETE /api/outreach/{outreach_id}
PATCH  /api/outreach/{outreach_id}/status
GET    /api/outreach/{outreach_id}/history
POST   /api/outreach/{outreach_id}/test-send
```

Status transitions are validated. Test sends require the recipient to exactly match the authenticated user's profile email and are available only in development. Provider credentials remain backend-only. A test send changes the draft to `test_sent`; it never changes it to `sent`.

Example:

```powershell
curl.exe -H "Authorization: Bearer <access-token>" http://localhost:8000/api/profiles/me
```
