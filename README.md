# FounderConnect

**Discover relevant Indian startup founders. Build meaningful connections. Create personalised cold emails.**

FounderConnect is a full-stack platform that helps students and early-career professionals discover relevant founders at Indian startups and prepare personalised cold-email outreach.

Users can upload their resumes, build structured profiles, explore founder recommendations based on their skills and interests, generate personalised email drafts using AI, and manage their outreach activity from one dashboard.

## Live Demo

| Resource | Link |
|---|---|
| Live Application | https://founder-connect-two-rho.vercel.app |
| Backend API | https://founder-connect-api.onrender.com |
| API Documentation | https://founder-connect-api.onrender.com/docs |
| GitHub Repository | https://github.com/muskan-110/Founder_Connect |

## Key Features

- **Resume Parsing:** Upload a PDF resume and automatically extract relevant information, including skills, education, projects, and experience.
- **Profile Management:** Review and edit extracted profile information.
- **Founder Discovery:** Explore founders associated with curated Indian startups.
- **Explainable Matching:** Rank founders using weighted matching signals such as skills, industry interests, education, experience, and text similarity.
- **AI-Powered Email Generation:** Generate personalised cold-email drafts using profile information and matching evidence.
- **Editable Email Drafts:** Review, edit, and save generated emails.
- **Outreach Management:** Track outreach statuses and maintain an event history.
- **Data Research Pipeline:** Discover, extract, validate, deduplicate, and review startup and founder records before importing them.
- **Authentication and Security:** Supabase authentication, protected backend endpoints, ownership checks, and database-level access controls.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, Bootstrap 5 |
| Backend | Python, FastAPI |
| Database | PostgreSQL, Supabase |
| ORM and Migrations | SQLAlchemy 2.0, Alembic |
| Authentication | Supabase Auth, JWT verification |
| Resume Processing | PyMuPDF |
| Matching | Weighted scoring, TF-IDF-style text similarity, cosine similarity |
| AI Integration | OpenRouter |
| Email Provider Integration | Resend (restricted test-email workflow) |
| Deployment | Vercel, Render |
| Version Control | Git, GitHub |

## Architecture

FounderConnect follows a modular monolithic architecture. The frontend, backend, database, and data discovery pipeline have separate responsibilities.

### High-Level Architecture

```text
                 USER
                   |
                   v
          React + Vite Frontend
                (Vercel)
                   |
              REST API
                   |
                   v
             FastAPI Backend
                (Render)
                   |
        +----------+----------+
        |          |          |
        v          v          v
    Supabase   OpenRouter   Resume
    PostgreSQL   (LLM)     Processing
        |
        v
   User Profiles
   Startups
   Founders
   Contacts
   Outreach
   Audit Events


       Separate Data Pipeline
                 |
       Discovery and Extraction
                 |
       Validation and Deduplication
                 |
          Human Review
                 |
          Database Import
```

### Main Backend Modules

- `routes/` – API endpoints for profiles, founders, startups, matching, contacts, and outreach.
- `services/` – Business logic for resume processing, matching, email generation, and outreach workflows.
- `models/` – SQLAlchemy database models.
- `schemas/` – Pydantic request and response schemas.
- `security/` – Authentication and authorization logic.
- `utils/` – Shared utilities and exception handling.

## Project Structure

```text
FounderConnect/
│
├── backend/
│   ├── alembic/
│   │   └── versions/
│   ├── app/
│   │   ├── models/
│   │   ├── routes/
│   │   ├── schemas/
│   │   ├── security/
│   │   ├── services/
│   │   └── utils/
│   ├── tests/
│   ├── requirements.txt
│   └── alembic.ini
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── context/
│   │   ├── lib/
│   │   └── pages/
│   ├── package.json
│   └── vite.config.js
│
├── data_pipeline/
│   ├── discovery/
│   ├── extraction/
│   ├── processing/
│   ├── research/
│   ├── review/
│   ├── database/
│   └── tests/
│
├── database/
│   ├── migrations/
│   ├── schema.sql
│   └── seed.sql
│
├── docs/
│   ├── DATA_DISCOVERY_METHODOLOGY.md
│   └── DATA_DISCOVERY_COSTS.md
│
├── IMPLEMENTATION_STATUS.md
├── README.md
└── .gitignore
```

## Local Setup

### Prerequisites

- Python 3.11+
- Node.js and npm
- PostgreSQL or a Supabase project
- Git

### 1. Clone the repository

```bash
git clone https://github.com/muskan-110/Founder_Connect.git
cd Founder_Connect
```

### 2. Backend setup

Create and activate a virtual environment:

**Windows PowerShell**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r backend/requirements.txt
```

Create the backend environment file:

```bash
```

Copy `backend/.env.example` to `backend/.env` and configure the required values.

Run the backend from the repository root:

```bash
uvicorn app.main:app --app-dir backend --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 3. Frontend setup

Open another terminal:

```bash
cd frontend
npm install
```

Create `frontend/.env` using `frontend/.env.example` and configure:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
VITE_SUPABASE_URL=your_supabase_project_url
VITE_SUPABASE_ANON_KEY=your_supabase_public_anon_key
```

Start the frontend:

```bash
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

## Database Setup

FounderConnect uses PostgreSQL hosted on Supabase.

1. Create a Supabase project.
2. Configure the PostgreSQL connection string in `backend/.env`.
3. Configure the Supabase URL and authentication settings.
4. For a fresh database, use the documented initial schema setup in `database/migrations/001_initial_schema.sql` and apply subsequent migrations in order, or use the Alembic workflow where appropriate.
5. Ensure the database schema and migration revision are consistent before running migrations.

The application uses SQLAlchemy for database access and Alembic for schema migration management.

**Important:** The existing deployed database has already been initialized and its schema has been reconciled with the application. Do not rerun the initial schema against that database.

## Data Pipeline

The data pipeline is independent of the main API application. It prepares startup, founder, and contact records before they are imported into the application database.

Its workflow includes:

1. Startup discovery.
2. Website and information extraction.
3. Founder research.
4. Contact discovery and verification.
5. Data normalization and validation.
6. Deduplication and evidence preservation.
7. Human review and approval.
8. Database import.

Pipeline documentation:

- [Data Pipeline README](data_pipeline/README.md)
- [Data Discovery Methodology](docs/DATA_DISCOVERY_METHODOLOGY.md)
- [Data Discovery Costs](docs/DATA_DISCOVERY_COSTS.md)

The pipeline commands are documented in `data_pipeline/README.md`.

## Matching Methodology

Founder recommendations are generated using a weighted scoring system:

| Signal | Weight |
|---|---:|
| Skills overlap | 35% |
| Industry relevance | 25% |
| Education relevance | 15% |
| Experience and project relevance | 15% |
| Text similarity | 10% |

The resulting score is used to rank founders and provide matching evidence.

The approach is intentionally lightweight and explainable, making it suitable for an MVP while leaving room for future semantic matching improvements.

## AI Email Generation

The email generation service uses OpenRouter when configured.

It receives structured information about the user's profile, the selected founder, startup context, and matching evidence.

The service generates a personalised email draft, validates the structured response, and saves the result for user review.

A deterministic template-based fallback is available if the LLM provider is unavailable.

## Security Considerations

- Supabase authentication protects user sessions.
- Backend endpoints validate authentication and authorization.
- User profiles and outreach records are protected through ownership checks.
- Database Row Level Security is used to restrict access.
- Contact and source records are restricted to trusted server-side operations.
- API keys and database credentials are stored in environment variables.
- The Supabase service-role key must never be exposed in frontend code or committed to GitHub.
- Resume files are intended to remain private and should not be exposed through public URLs.

Real founder outreach is not enabled for the assignment demonstration. Test emails are intended only for the authenticated user's own email address.

## Testing

Run backend tests from the repository root:

```bash
python -m pytest backend/tests -v
```

Compile backend modules:

```bash
python -m compileall backend
```

Build the frontend:

```bash
cd frontend
npm run build
```

Some database-specific constraints and PostgreSQL behaviours require testing against a real PostgreSQL/Supabase instance.

## Limitations and Future Improvements

The current MVP uses a curated dataset and a lightweight matching algorithm. Its coverage and semantic understanding can be improved.

Planned improvements include:

- Expanding the verified Indian startup and founder database.
- Improving matching with sentence embeddings and evaluation datasets.
- Adding source freshness and confidence tracking.
- Improving contact discovery and verification coverage.
- Introducing background workers for expensive processing.
- Adding private object storage for resumes.
- Implementing rate limits and usage monitoring.
- Adding outreach reminders and response analytics.

## Methodology

For the detailed explanation of the problem approach, data sourcing, email discovery, matching, personalisation, tools, architecture, costs, limitations, and future direction, refer to the separate **FounderConnect Methodology** document submitted with this project.

---

**FounderConnect – Quality of connection over quantity of outreach.**
