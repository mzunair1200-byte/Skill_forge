# SkillForge AI — Backend (FastAPI)

Work in progress. Build plan: `../plan.md` (Phases 0–1 done).

## Setup (Windows, Python 3.14)

```powershell
cd "SkillForge AI\skillforge-backend"
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m spacy download en_core_web_sm
.\.venv\Scripts\python.exe scripts\check_models.py
```

The first run of `check_models.py` downloads the `all-MiniLM-L6-v2` embedding model (~90 MB) into the Hugging Face cache.

Optional: copy `.env.example` to `.env` to change settings (database URL, CORS origins, upload folder).

## Run

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

- API base: http://localhost:8000/api (health check: `/api/health`)
- Interactive docs: http://localhost:8000/docs
- Tables are created automatically on startup in `skillforge.db` (SQLite).
- If port 8000 is busy, use another (`--port 8001`) and set `VITE_API_BASE_URL` in the frontend `.env` to match.

## Test

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Tests use a temporary database and upload folder, deleted afterwards.

## API so far

Every `/profiles/{id}/...` request needs the browser's session token in `X-Session-Token` (or `Authorization: Bearer <token>`). A profile that belongs to another token answers 404. Errors are `{"detail": "<plain message>"}`.

| Method | Path | Notes |
|---|---|---|
| GET | `/api/health` | `{status, models_loaded}` |
| POST | `/api/profiles` | creates an anonymous profile for this token |
| GET | `/api/profiles/{id}` | `{profile, education, experience, projects, skills}` |
| PUT | `/api/profiles/{id}` | `career_goal`, `academic_background`, `interests` |
| DELETE | `/api/profiles/{id}` | deletes all data and stored files |
| GET | `/api/profiles/{id}/skills` | active skills |
| PUT | `/api/profiles/{id}/skills` | `{skills: [...]}` full replace (removed skills are remembered) |
| GET | `/api/roles` | career roles with `required_skills_count` (empty until seed data, Phase 2) |
