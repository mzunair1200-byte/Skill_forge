# SkillForge AI — Backend (FastAPI)

Build plan: `../plan.md` (Phases 0–6 done: the frontend uses this backend for Resume, Skills, Skill gaps and Learning plan).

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

## Seed the database

```powershell
.\.venv\Scripts\python.exe scripts\seed_db.py
```

Loads `data/seed/*.json` (156 skills with aliases, 5 career roles, prerequisites, 125 learning resources). Safe to run again: it updates in place. It stops with a list of problems if the seed files are invalid (unknown skill ids, alias clashes, prerequisite cycles…). **Before any demo, a person must work through `data/seed/REVIEW.md`.**

If you change a table definition during development, delete `skillforge.db` and seed again (no migrations yet).

## Run

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8001
```

- API base: http://localhost:8001/api (health check: `/api/health`)
- Interactive docs: http://localhost:8001/docs
- Port 8001 is used because 8000 is taken by another project on the dev machine. The frontend `.env` points at 8001.
- Tables are created automatically on startup in `skillforge.db` (SQLite).
- Startup takes ~45 s: it loads the embedding model and pre-computes one vector per skill. `/api/health` shows `models_loaded: true` when ready. Set `LOAD_MODELS=false` to skip this while working on non-AI endpoints.

## Run the whole app

1. Start the backend (above) and wait until `/api/health` shows `models_loaded: true`.
2. In `../skillforge-frontend`: copy `.env.example` to `.env` (first time), then `npm install` and `npm run dev`.
3. Open http://localhost:5173. Make sure the **Example data** switch in the header is off.

Resume, Skills, Skill gaps and Learning plan use the server; Careers, Portfolio and Job market still show example data and say so.

## Test

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Tests use a temporary database and upload folder, deleted afterwards. Tests that need the embedding model share one copy, loaded once per run (~40 s), so a full run takes about 2 minutes.

Sample resumes for the tests (all fictional people) live in `tests/fixtures/resumes/`. To regenerate them:

```powershell
.\.venv\Scripts\python.exe scripts\make_sample_resumes.py
```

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
| GET | `/api/roles` | career roles with `required_skills_count` (needs `seed_db.py`) |
| POST | `/api/profiles/{id}/resume` | multipart field `file` (PDF/DOCX, ≤ 5 MB). 415 wrong type, 413 too big, 422 unreadable/password-protected |
| POST | `/api/profiles/{id}/resume/analysis` | analyses the uploaded resume: `{ats_result, extracted_skills}` (full skill list after merging). 422 if too little text. The file is deleted afterwards |
| GET | `/api/profiles/{id}/resume/analysis` | latest ATS result, 404 if none |

| POST | `/api/profiles/{id}/skill-gap` | `{role_id}` → skill gap report: each role skill matched / partial / missing with priority (uses confirmed skills only). 404 unknown role |

| POST | `/api/profiles/{id}/learning-path` | `{role_id}` → ordered learning plan: gap skills plus missing prerequisites, each with up to 3 relevance-checked resources (or `no_resources_found`). Reuses the latest gap report unless the skills changed |

Resume, skill-gap and learning-path endpoints answer 503 while the models are still loading. Learning resources are read once at startup: restart the server after running `seed_db.py` again.

Scoring weights and thresholds are in `app/config.py` (`ScoringConfig`). `T_PARTIAL` was calibrated to 0.55 on real skill pairs (see `../plan.md` progress log).
