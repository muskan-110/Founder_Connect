# FounderConnect

FounderConnect is a SaaS-style platform for discovering relevant Indian startup founders and preparing personalized cold-email outreach. This repository is built in phases; Phase 1 provides the database foundation and backend configuration.

## Technology stack

- Python 3.11+
- FastAPI
- SQLAlchemy 2.0
- Pydantic Settings
- PostgreSQL / Supabase
- Alembic
- React + Vite (reserved for a later phase)

## Architecture

The application uses a modular monolith. The API and domain models live under `backend/app`, database migrations live under `database/migrations` and `backend/alembic`, and future data discovery belongs in `data_pipeline`.

```text
proofr_assignment/
├── backend/
├── frontend/
├── database/
├── data_pipeline/
├── docs/
├── IMPLEMENTATION_STATUS.md
├── README.md
└── .gitignore
```

## Local setup

```powershell
cd C:\Users\Muskan\OneDrive\Desktop\Proofr_assignment
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
copy backend\.env.example backend\.env
python -m uvicorn app.main:app --app-dir backend --reload
```

Set `DATABASE_URL` in `backend/.env` if a database health check is required. The app starts without a database connection.

## Supabase setup

1. Create a Supabase project.
2. Copy the PostgreSQL connection URI from Supabase.
3. Set `DATABASE_URL` to that URI in `backend/.env`.
4. Run `001_initial_schema.sql` in Supabase SQL Editor. This is the recommended Supabase setup method for the initial schema.
5. Alternatively, run the SQLAlchemy Alembic migration through the backend after configuring direct PostgreSQL access.

For this project, the migration SQL file is the primary Supabase setup artifact. Alembic is the application migration workflow for subsequent schema changes.

## Alembic

```powershell
cd backend
alembic upgrade head
alembic revision --autogenerate -m "describe change"
alembic downgrade -1
```

## Tests

```powershell
cd C:\Users\Muskan\OneDrive\Desktop\Proofr_assignment
python -m compileall backend
python -m pytest backend/tests -v
```

PostgreSQL constraints and ARRAY/JSONB behavior require a real PostgreSQL/Supabase instance; SQLite tests only verify portable model metadata and API behavior.

## Supabase security

The initial database migration enables Row Level Security on every application table. Public discovery is limited to startups, founders, and startup-founder relationships. Contact and source evidence are restricted to trusted server operations. User profiles and outreach are scoped to `auth.uid()` for authenticated browser access.

Configure `DATABASE_URL` for FastAPI only. Never put a Supabase service-role key in React, Vite environment variables, or repository files.

## Data pipeline

Phase 3 discovery commands are documented in [data_pipeline/README.md](/C:/Users/Muskan/OneDrive/Desktop/Proofr_assignment/data_pipeline/README.md). The methodology and cost estimate are in [docs/DATA_DISCOVERY_METHODOLOGY.md](/C:/Users/Muskan/OneDrive/Desktop/Proofr_assignment/docs/DATA_DISCOVERY_METHODOLOGY.md) and [docs/DATA_DISCOVERY_COSTS.md](/C:/Users/Muskan/OneDrive/Desktop/Proofr_assignment/docs/DATA_DISCOVERY_COSTS.md).

```powershell
python -m data_pipeline.main discover
python -m data_pipeline.main extract
python -m data_pipeline.main research-emails
python -m data_pipeline.main review
python -m data_pipeline.main report
```
