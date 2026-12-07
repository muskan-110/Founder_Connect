# FounderConnect Frontend

## Setup

```powershell
cd C:\Users\Muskan\OneDrive\Desktop\Proofr_assignment\frontend
npm install
copy .env.example .env
npm run dev
```

Set:

- `VITE_API_BASE_URL=http://localhost:8000`
- `VITE_SUPABASE_URL=<project URL>`
- `VITE_SUPABASE_ANON_KEY=<public anon key>`

The Supabase anon key is public and must not be confused with the service-role key.

## Build

```powershell
npm run build
npm run preview
```
