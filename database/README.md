# FounderConnect Database

## Tables

- `startups`: discovered companies, domains, stage, location, and technology information.
- `founders`: founder identity and original/normalized LinkedIn profile URLs.
- `startup_founders`: traceable many-to-many company/founder affiliations.
- `founder_contacts`: discovered contact records and verification evidence.
- `sources`: evidence links supporting records or information.
- `user_profiles`: user resume and career information for future matching.
- `outreach`: generated drafts and controlled test/send status tracking.

## Relationships

Startups and founders are related through `startup_founders`. Founder contacts belong to founders. Sources may be attached to startups, founders, or contacts and preserve the supporting URL. Outreach belongs to both a user profile and a founder.

## Duplicate prevention

Startup domains and LinkedIn URLs are normalized before comparison. Unique partial indexes allow null values while preventing duplicate available domains and profiles. `startup_founders` has a composite unique constraint so a founder can belong to multiple startups and a startup can have multiple founders.

## Verification and evidence

`founder_contacts.verification_status` is limited to `verified`, `unverified`, `invalid`, and `unknown`. A `verified` contact must include both `verified_at` and `verification_method`. Guessed addresses must never be marked verified.

The `sources` table preserves where information was found, how it was classified, and when it was accessed.

## Migration

For Supabase, paste `database/migrations/001_initial_schema.sql` into the Supabase SQL Editor and run it once.

For application migrations, configure `DATABASE_URL` and run:

```powershell
cd backend
alembic upgrade head
```

PostgreSQL validation requires a real PostgreSQL/Supabase instance. The SQLite test suite is intentionally limited to portable application behavior.

## Supabase Row Level Security

RLS is enabled on all seven application tables. Public discovery data is intentionally limited to:

- `startups`
- `founders`
- `startup_founders`

The public read policies allow `anon` and `authenticated` users to select those three tables. No public or authenticated write policy is created for discovery data. Founder contacts and source evidence have no browser-table policies and are therefore inaccessible through Supabase client roles.

`user_profiles` is owned through `auth_user_id`. Authenticated users can only select, insert, update, and delete profiles that match `auth.uid()`. Profile inserts must set `auth_user_id` to the current authenticated user.

`outreach` is owned indirectly through its `user_profile_id`. Authenticated users can access outreach rows only when the linked profile belongs to `auth.uid()`.

Service-role policies document the trusted server boundary. FastAPI should use `DATABASE_URL` for a server-side PostgreSQL connection, not the Supabase anon or service-role key in browser code. Direct server connections may execute backend operations without client-visible RLS policies. Never place the service-role key in React, Vite variables, or repository files.
