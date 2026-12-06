# SkillForge AI — Backend (FastAPI)

The backend for the SkillForge AI frontend (`../skillforge-frontend`). It runs three modules from the SRDS:

| Module | What it does | Endpoint |
|---|---|---|
| Resume Analyzer | Reads a PDF/Word resume, scores it out of 100 (5 criteria), extracts and normalizes skills, education, experience and projects | `/profiles/{id}/resume` |
| Career Recommendation Engine | Ranks all 29 careers for the user from skill match, profile similarity, job demand (sample data) and interests, with a plain explanation | `/profiles/{id}/recommendations` |
| Skill Gap Analyzer | Compares the user's confirmed skills with a career, a job-board post or a pasted job post: matched / partly there / missing, ranked by priority; job board with search and filters | `/profiles/{id}/skill-gap`, `/profiles/{id}/job-posts` |
| Learning Path Generator | Orders the gaps (adding missing prerequisites) and picks relevance-checked free resources for each step | `/profiles/{id}/learning-path` |

Career Recommendation, AI Portfolio Advisor and Job Market Analytics are not built yet; the frontend shows example data for them.
Build history and decisions: `../plan.md` (phases 0–7 and progress log). Team checklist: `../HANDOFF.md`.

---

## 1. Requirements

- **Python 3.12+** (developed and tested on 3.14.2, Windows 10)
- **Node.js 20.19+ or 22.12+** for the frontend
- About **2 GB** of disk for the Python packages (PyTorch CPU) and an internet connection for the first setup
- No GPU needed

## 2. Setup (first time)

From the repository root, in PowerShell:

```powershell
cd "SkillForge AI\skillforge-backend"
py -3.14 -m venv .venv                     # or: py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m spacy download en_core_web_sm
.\.venv\Scripts\python.exe scripts\check_models.py
```

`check_models.py` loads both AI models and prints two similarities (PostgreSQL vs MySQL should be clearly higher than PostgreSQL vs Painting). The first run downloads the `all-MiniLM-L6-v2` embedding model (~90 MB) into the Hugging Face cache.

On macOS/Linux use `python3 -m venv .venv` and `.venv/bin/python` instead of `.\.venv\Scripts\python.exe`.

## 3. Seed the database

```powershell
.\.venv\Scripts\python.exe scripts\seed_db.py
```

Creates `skillforge.db` (SQLite) and loads `data/seed/*.json`: 171 skills with 513 aliases (36 of them Urdu), 10 career roles (137 role skills), 113 prerequisite links and 181 learning resources. Safe to run again (updates in place). It stops with a list of problems if the seed files are invalid (unknown skill ids, alias clashes, prerequisite cycles, wrong role ids).

**Before any demo, a person must work through `data/seed/REVIEW.md`** (every resource link and a few data decisions).

There are no database migrations yet: after changing a table definition, delete `skillforge.db` and seed again (then load the job posts again too).

### 3b. Load the sample job posts

```powershell
.\.venv\Scripts\python.exe scripts\load_job_posts.py
```

Loads `data/jobs/sample_job_posts.json` (984 **synthetic** posts written for testing, not real adverts; see `data/jobs/README.md`), maps titles to roles, finds skills with the resume extractor and builds the per-role statistics the Skill Gap Analyzer uses (`posting_frequency`, market insights). Takes about 2 minutes (it loads the NLP models) and prints a data-quality summary. Safe to run again. The server does not need a restart. Without this step the skill gap still works on role requirements only (`market_data_used: false`).

## 4. Run

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8001
```

- API: http://127.0.0.1:8001/api — health check `/api/health`, interactive docs http://127.0.0.1:8001/docs
- Port **8001** is used because 8000 is taken by another project on the development machine. The frontend `.env` points at 8001.
- The server answers within seconds (about 8 s on the development laptop). The AI models load in the background (about a minute, mostly importing PyTorch); meanwhile profiles, skills and careers already work, and the resume, skill-gap and learning-path endpoints answer 503 "still starting up". `/api/health` shows `models_status`: `loading`, then `ready` (or `failed`).
- The embedding model is read from the local cache (no online check once it has been downloaded), and the pre-computed skill/resource vectors are saved in `storage/cache/`, so later starts skip recomputing them.
- Learning resources are read once at startup: restart the server after running `seed_db.py` again.

## 5. Run the whole app

1. Start the backend (section 4) and wait for `models_loaded: true`.
2. In another terminal:
   ```powershell
   cd "SkillForge AI\skillforge-frontend"
   copy .env.example .env      # first time only
   npm install                 # first time only
   npm run dev
   ```
3. Open the address Vite prints (usually http://localhost:5173; if that port is busy it uses 5174, which the backend also accepts).
4. Make sure the **Example data** switch in the header is **off**.

Resume, Skills, Skill gaps and Learning plan use the server. Careers, Portfolio and Job market still show example data and say so on the page. A sample resume to try: `tests/fixtures/resumes/strong.pdf`.

## 6. Test

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

97 tests. They use a temporary database and upload folder (deleted afterwards) and load the real AI models once per run, so a full run takes about 3 minutes.

The sample resumes in `tests/fixtures/resumes/` are fictional people (NFR-S14). To regenerate them: `.\.venv\Scripts\python.exe scripts\make_sample_resumes.py`.

**Edge-case resumes** (Phase E7): `tests/fixtures/edge_resumes/` holds 13 made-up resumes (two columns, skills in a table, unusual or no headings, very short, six pages, image only, misspellings, negations, everyday words such as go / swift / spring, non-technical, mixed English and Urdu, tools that used to be grouped) with `expected.json`, written before the first run. `tests/test_edge_resumes.py` checks them in pytest; `scripts\check_edge_resumes.py` checks them against a running backend and prints the Markdown table used in `HANDOFF.md`. Regenerate with `scripts\make_edge_resumes.py`.

## 7. Configuration

### Settings (environment variables or `.env`, see `.env.example`)

| Variable | Default | Meaning |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./skillforge.db` | SQLAlchemy URL; PostgreSQL later by changing only this |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Allowed frontend origins (comma-separated) |
| `CORS_ORIGIN_REGEX` | `http://(localhost\|127\.0\.0\.1)(:\d+)?` | Development: any localhost port. Set it empty in production |
| `UPLOAD_DIR` | `storage/uploads` | Where resumes wait for analysis (deleted right after) |
| `MAX_UPLOAD_MB` | `5` | Largest accepted resume |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Sentence Transformers model |
| `SPACY_MODEL` | `en_core_web_sm` | spaCy model (used for tokenising) |
| `CONFIG_VERSION` | `v1` | Stored with every result |
| `LOAD_MODELS` | `true` | `false` skips the AI models (AI endpoints answer 503) |
| `CACHE_DIR` | `storage/cache` | Saved skill/resource vectors (safe to delete; rebuilt on the next start) |
| `SEED_DIR` | `data/seed` | Seed files for `seed_db.py` |

### Scoring settings (`app/config.py`, `ScoringConfig`; SRDS 4.3.3)

| Setting | Value | Used by |
|---|---|---|
| `ATS_WEIGHTS` | sections 0.20, contact 0.15, structure 0.20, readability 0.20, content 0.25 | Resume score |
| `ATS_LOW_SCORE` | 0.75 (a criterion below this gets a suggestion) | Resume score |
| `MIN_WORDS` | 50 (fewer readable words → 422) | Resume |
| `T_SKILL_MATCH` / `T_FLAG_MIN` | 0.80 / 0.55 (map / flag for review / drop an unknown resume term) | Skill extraction |
| `T_PARTIAL` | **0.55** (calibrated; plan started at 0.65) | Skill gap: "partly there" |
| `ALPHA` | 0.6 (role importance vs job-post frequency, when posting data exists) | Skill gap |
| `MIN_ROLE_POSTS` | 30 (fewer posts for a role → its frequencies are not used) | Job-post data (FR-71) |
| `TREND_WINDOW_DAYS` / `TREND_MIN_WINDOW_POSTS` | 182 / 15 (last 6 months vs the 6 before; each needs 15 posts) | Market insights trend |
| `DEMAND_HIGH` / `DEMAND_MODERATE` / `TREND_RISING` | 0.60 / 0.30 / +0.08 | Market insights demand label |
| `MAX_EXTRA_INSIGHTS` / `EXTRA_INSIGHT_MIN_FREQ` | 5 / 0.15 | Skills common in posts but not on the role list (FR-28) |
| `IMPORTANCE_SCALE` | required 1.0, preferred 0.6, bonus 0.3 | Skill gap |
| `REC_WEIGHTS` | skill match 0.40, profile similarity 0.30, job demand 0.20, interest 0.10 (rescaled over the factors used) | Career recommendations |
| `REC_SIM_LOW` / `REC_SIM_HIGH` | 0.10 / 0.70 (cosine → 0–1 line, clipped) | Career recommendations |
| `PARTIAL_CREDIT` | 0.5 | Career skill match: a "partly there" skill counts half |
| `MIN_JOB_POST_SKILLS` | 3 (a pasted job post must name at least this many known skills) | Skill gap (pasted job post) |
| `PRIORITY_HIGH` / `PRIORITY_MEDIUM` | 0.6 / 0.3 | Skill gap priority bands |
| `RELEVANCE_WEIGHTS` | covered 0.4, text 0.3, topics 0.3 | Learning resources |
| `RELEVANCE_THRESHOLD` | 0.65 | Learning resources |
| `MAX_RESOURCES` | 3 per step | Learning path |
| `HOURS_PER_WEEK` | 8 | Week estimates |

## 8. API

Base path `/api`. **Accounts (FR-02):** start as a guest (`/auth/guest`, no email or password), sign up, or log in to get a login token; a guest can later sign up with `/auth/upgrade` and keeps the same account, profile and results; send it as `Authorization: Bearer <token>` (or `X-Session-Token`). Only its SHA-256 hash is stored (`auth_session`), passwords only as salted scrypt hashes. Each account owns one profile, created at sign-up. Every `/profiles/{id}/...` route needs a valid login: missing token → 401 "Please log in to continue.", ended/unknown login → 401 "Your login has ended. Please log in again.", a profile of another account → **404** "Profile not found." (NFR-S12). "Remember me" logins last 30 days, others 24 h; 5 wrong passwords for one email within 15 min → 429. Errors are always `{"detail": "<plain message>"}` (NFR-S07). Response fields match the frontend's `src/API_Client/types.ts`.

| Method | Path | Request | Response / notes |
|---|---|---|---|
| GET | `/health` | — | `{status, models_loaded, models_status}` |
| POST | `/auth/guest` | optional `{remember_me}` | `{token, expires_at, account, profile_id}` (201); `account.is_guest` true, `email` null |
| POST | `/auth/upgrade` | `{name, email, password, remember_me}` (logged in as a guest) | same as register; same account and profile, old guest tokens end. 400 not a guest / bad fields, 409 email taken |
| POST | `/auth/register` | `{name, email, password, remember_me}` | `{token, expires_at, account, profile_id}` (201). 400 bad name/email/password (8+ chars with a letter and a number), 409 email taken |
| POST | `/auth/login` | `{email, password, remember_me}` | same as register. 401 wrong email or password (one message for both), 429 too many attempts |
| POST | `/auth/logout` | — | `{success, message}`; ends this login |
| GET | `/auth/me` | — | `{account, profile_id}` (re-creates the profile if the user deleted their data) |
| DELETE | `/auth/account` | — | `{success, message}`; deletes the account, profile, every result and stored file |
| POST | `/profiles` | optional `{career_goal, academic_background, interests}` | `Profile` (201); only when the account has none (409 otherwise) |
| GET | `/profiles/{id}` | — | `{profile, education, experience, projects, skills}` |
| PUT | `/profiles/{id}` | `{career_goal?, academic_background?, interests?, experience_level?, preferred_industry?}` | `Profile`; `experience_level` is "" / student / fresh_graduate / 1_3_years / 3_plus_years |
| DELETE | `/profiles/{id}` | — | `{success, message}`; deletes every row and stored file (FR-08) |
| GET | `/profiles/{id}/skills` | — | `ProfileSkill[]` (active skills) |
| PUT | `/profiles/{id}/skills` | `{skills: ProfileSkill[]}` | full replace; removed skills are remembered so resume analysis won't re-add them; resume wording kept as evidence (FR-06) |
| GET | `/roles` | — | `CareerRole[]` with `required_skills_count` |
| POST | `/profiles/{id}/resume` | multipart field `file` (PDF/DOCX ≤ 5 MB) | `{resume_id, message, file_name}` (201). 415 wrong/fake type, 413 too big, 422 damaged or password-protected |
| POST | `/profiles/{id}/resume/analysis` | — | `{ats_result, extracted_skills, stages}`; `extracted_skills` is the profile's **full** skill list after merging; `stages` = the real steps `[{key, label, ms, detail}]` (read, sections, extract, match, score, save) with real numbers, played back by the Resume page. Skills the resume says are unknown or only planned ("no experience with Java", "currently learning Docker") are left out. 422 if too little readable text. File and raw text deleted afterwards (NFR-S04/S09) |
| GET | `/profiles/{id}/resume/analysis` | — | latest `AtsResult`, 404 if none |
| GET | `/profiles/{id}/job-posts` | query `q`, `role_id`, `city`, `sort` (`match` = biggest share of skills you have first, or `newest`), `page`, `page_size` (max 50) | `{items, total, page, page_size, cities, sample_data}`; each item: title, company, location, posted_at, role, `experience` (plain words read from the post: "Entry level", "2+ years", "Not stated"), `skills` with `have`, `have_count`, `skill_count`, `sample_data`. Search matches title, company, city, career and skill names. Posts with fewer than 3 known skills are left out. Database only, so it works while the models load (Phase F2) |
| POST | `/profiles/{id}/skill-gap` | `{role_id}` **or** `{job_post_id}` (a job-board post, Phase F2: `source: "job_post"`, the response also has `job_post` with the full text; 404 unknown post) **or** `{job_description, job_title?}` (20–8000 characters) | `SkillGapReport`; uses confirmed skills only; 404 unknown role. **Pasted job post (Phase E3):** skills found with the resume extractor; lines under "nice to have / preferred / bonus / a plus" (or saying so themselves) are `preferred`, the rest `required`; the report has `source: "job_description"`, `job_title`, no `role_id`, no job-post data; fewer than 3 known skills → 400 with a plain message; both or neither field → 400. With enough job posts for the role (`MIN_ROLE_POSTS`): `market_data_used: true`, items get `posting_frequency`, `market_insights` = one line per gap skill seen in the posts + up to 5 `in_role_profile: false` observations (FR-28), `market_data: {role_post_count, sample_data, period_start, period_end}` (`sample_data` true = synthetic sample posts, always labelled so) |
| POST | `/profiles/{id}/recommendations` | — | `CareerRecommendation[]` for all 29 careers, best first (Algorithm 5.3; the similarity factor compares the profile with each career's title + skills since Phase F3b): `final_score`, `skill_match_score`, `semantic_score`, `demand_score` (null without job data), `interest_score` (null without interests / industry / goal), `explanation` built from the real numbers, `top_matching_skills`, `key_missing_skills`, `contributions` (points each factor added, null if not used), `required_skills`, `post_count` + `sample_data` (job posts behind the demand factor). Saves a `recommendation_run` with the rescaled weights. 400 without confirmed skills, 503 while models load |
| POST | `/profiles/{id}/learning-path` | `{role_id}` | `LearningPath`; reuses the latest gap report unless the skills changed since; 404 unknown role |

Typical times on the development laptop: resume analysis 0.6–1.1 s (limit 30 s, NFR-P03), skill gap 0.4 s (limit 10 s, NFR-P04), learning path 0.6 s (limit 15 s, NFR-P06).

## 9. Code map

```
app/
  main.py            app, CORS, routers, model loading at startup
  config.py          Settings (.env) + ScoringConfig
  db.py, ids.py, errors.py
  security.py        login token -> account; get_owned_profile (every profile route uses it)
  passwords.py       salted scrypt password hashes
  seed.py            seed validation + idempotent upsert
  models/            SQLAlchemy tables (SRDS 5.3.2)
  schemas/           request/response models (= frontend types.ts)
  api/               auth, profiles, roles, resume, skill_gap, learning_path
  nlp/               embedding_service, skill_dictionary, skill_extractor, skill_normalizer
  services/
    auth_service.py    sign up, log in (+ wrong-password limit), log out, delete account
    profile_service.py
    resume_analyzer/   validator, text_extractor, sections, ats_scorer, entries, service
    skill_gap_service.py   Algorithm 5.2 + market insights + pasted job posts
    recommendation_service.py  Algorithm 5.3: rank careers (skill match, similarity, demand, interest)
    market/job_data.py read/validate job-post files, map titles to roles, find skills, rebuild statistics
    learning_path/     sequencer, relevance_scorer, service
data/seed/           skills, roles, prerequisites, resources (+ REVIEW.md)
data/jobs/           sample_job_posts.json (SYNTHETIC), role_title_rules.json, README.md
scripts/             check_models.py, seed_db.py, load_job_posts.py, make_sample_job_posts.py, make_sample_resumes.py, make_edge_resumes.py, check_edge_resumes.py, screenshot_app.py
tests/               pytest suite + fixtures/resumes (fictional)
```

## Admin dashboard (Phase F6)

An admin sees `#admin` in the app (accounts, resumes analysed, sign-ups per day, most chosen careers, most missing
skills, data checks, accounts list). Nobody can make themselves an admin from the app. Sign up first, then:

```powershell
.\.venv\Scripts\python.exe scripts\make_admin.py --email you@example.com
.\.venv\Scripts\python.exe scripts\make_admin.py --list
.\.venv\Scripts\python.exe scripts\make_admin.py --email you@example.com --remove
```

API: `GET /api/admin/overview`, `GET /api/admin/accounts?q=&page=&page_size=` (admins only; everyone else gets 404).
