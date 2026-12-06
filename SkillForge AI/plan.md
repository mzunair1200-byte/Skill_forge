# SkillForge AI — Backend build plan (Resume Analyzer, Skill Gap Analyzer, Learning Path Generator)

> **Instructions for Claude Code — read before every session**
> 1. Read `E:\h.pr\CLAUDE.md` first (project map), then this file.
> 2. Do **one phase per session**, in order. Don't start a phase until the one before it is ticked.
> 3. Within a phase, do the tasks in order and tick each box (`- [x]`) in this file as you finish it.
> 4. A phase is done only when every item under **Check** passes. Paste the real command output in your summary; never claim a check passed without running it.
> 5. After each phase: update `CLAUDE.md` (folder layout, API, commands, change log) and add a line to the **Progress log** at the bottom of this file.
> 6. Follow the SRDS (`C:\Users\zunair\Downloads\SkillForge_AI_SRDS_Revised (2).pdf`). Sections are cited as "SRDS 5.6.4" etc. If this plan and the SRDS disagree, stop and ask.
> 7. Never put secrets in code (NFR-S11). Never use real people's personal data in tests or seed data (NFR-S14).
> 8. Responses must match the frontend types in `skillforge-frontend/src/API_Client/types.ts` field for field. If a field is unclear, read that file and the matching mock in `mockData.ts`.

---

## Background: where the project is and what we're building

**The project.** SkillForge AI is a COMSATS final year project (team: Muhammad Umer Rafiq and Haiqa Waheed; supervisor Dr. Muhammad Khalil Afzal). It is a web app that helps students and fresh graduates check their resume, see which skills they're missing for a career, and get a plan to learn them. The SRDS defines six modules: Resume Analyzer, Skill Gap Analyzer, Career Recommendation Engine, Personalized Learning Path Generator, AI Portfolio Advisor and Job Market Analytics Dashboard.

**What's done so far (frontend only, `skillforge-frontend/`):**
1. The React + TypeScript frontend exists for all six modules. It runs on built-in **example data** (mock mode) because there is no backend yet.
2. Earlier bug fixes and cleanup are listed in `SkillForge AI/CHANGES.md` (e.g. live mode never falls back to fake data, role changes reload results, skill edits are saved).
3. It was checked against the SRDS. Most screen requirements are met; the remaining gaps are listed in `CLAUDE.md` §14.
4. Full redesign (2026-11-25): Tailwind CSS (as the SRDS specifies), zinc + white theme, a guided 5-step journey (upload resume → review skills → pick a career → close skill gaps → build portfolio), plain-language text with no spec codes on screen, and muted nature photography on the landing and journey pages.
5. The frontend already calls a REST API (`src/API_Client/skillforgeApi.ts`) with the endpoints from SRDS Table 3.27. **The backend has to fit that API**, so the screens need no changes.

**What we're building now:** the **FastAPI backend** for the first three modules, so the journey's steps 1, 2 and 4 run on real results instead of example data:
- **Resume Analyzer**: read a PDF/DOCX resume, score it out of 100, extract and normalize the skills.
- **Skill Gap Analyzer**: compare the user's skills with a chosen career and rank what's missing.
- **Personalized Learning Path Generator**: turn the gaps into an ordered plan with relevance-checked learning resources.

The other three modules (Career Recommendation, AI Portfolio Advisor, Job Market Analytics) come later. Until then their pages keep showing example data, clearly labelled.

---

## System flow (decided 2026-11-29)

**Resume → Skills → Skill Gaps → Career → Learning → Portfolio → Job Market**

This is the order the user moves through the app, the order of the top navigation and the order of the journey steps. Each step uses what the step before it produced:

| # | Step | Page (hash) | Module | Uses | Produces | Built in |
|---|---|---|---|---|---|---|
| 1 | Resume | `resume` | Resume Analyzer | uploaded PDF/DOCX | ATS score + suggestions, extracted skills, education, experience, projects | **this plan** (Phase 3) |
| 2 | Skills | `profile` | Resume Analyzer (review, UC-04) + profile | extracted skills | confirmed skill profile, career goal, interests | **this plan** (Phases 1, 3) |
| 3 | Skill Gaps | `gaps` | Skill Gap Analyzer | confirmed skills + target role | gap report (matched / partly there / missing, priorities) | **this plan** (Phase 4) |
| 4 | Career | `recommendations` | Career Recommendation Engine | skills, interests, gaps per role | ranked careers; the user picks a target career | later (example data until then) |
| 5 | Learning | `learning` | Learning Path Generator | gap report for the chosen career | ordered roadmap with resources | **this plan** (Phase 5) |
| 6 | Portfolio | `portfolio` | AI Portfolio Advisor | profile, resume analysis, career goal | portfolio guidance | later (example data until then) |
| 7 | Job Market | `market` | Job Market Analytics | job posting data | demand, skill frequency, trends | later (example data until then) |

**How the target career works with this order.** Skill Gaps comes before Career, so the first gap report uses the career the user already has in mind: the role matching their **career goal** from step 2, else `role_fullstack_ai`, else the first role (the frontend already picks it this way: `pickInitialRole` in `ProfileContext.tsx`). The Skill Gaps page also has a career dropdown. In step 4 the user compares careers and picks one; that becomes the target career (`setSelectedRoleId`, saved as `roleChosen`). The gap report is then recalculated for it, and the learning plan in step 5 is always built from the gap report of the chosen career (`POST /learning-path` creates the report if it doesn't exist yet).

**Backend phases follow the same order:** Phase 3 (Resume + Skills) → Phase 4 (Skill Gaps) → Phase 5 (Learning). Career, Portfolio and Job Market are added later by the team in this order.

---

## 0. Decisions (final)

| Topic | Decision |
|---|---|
| Modules in this plan | Resume Analyzer, Skill Gap Analyzer, Personalized Learning Path Generator (+ the shared profile/skills/roles base they need) |
| Framework | FastAPI, Python **3.12+** (use 3.14 if spaCy and PyTorch install on it; else install Python 3.12 and use it, Phase 0) |
| Database | SQLite file for development via SQLAlchemy 2; PostgreSQL later by changing `DATABASE_URL` only |
| AI/NLP | spaCy `en_core_web_sm`, Sentence Transformers `all-MiniLM-L6-v2` (CPU), PyMuPDF (PDF), python-docx (DOCX) |
| Seed data | Claude drafts it; the team reviews it. Every resource URL must be checked by a person before any demo |
| Test resumes | Claude generates 6 made-up resumes (fictional people, no real personal data) |
| Frontend connection | Per-module live switch `VITE_LIVE_MODULES` (Phase 6). Modules not built yet keep example data and say so on the page |
| Ownership | This backend is the shared base. Career Recommendation, Portfolio and Job Market are added later by the team |
| Market data | Not available yet (Job Market module not built). Skill gap uses role importance only and reports "market insights not available" (SRDS 5.6.4, FR-30) |

---

## 1. Target folder structure

```
SkillForge AI/skillforge-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                     # FastAPI app, CORS, routers, startup model loading
│   ├── config.py                   # Settings (.env) + ScoringConfig (all weights/thresholds)
│   ├── db.py                       # engine, SessionLocal, Base, get_db dependency
│   ├── security.py                 # session token hashing + profile ownership check
│   ├── errors.py                   # plain-language error helpers ({"detail": "..."})
│   ├── models/                     # SQLAlchemy ORM
│   │   ├── __init__.py
│   │   ├── profile.py              # Profile, Education, Experience, Project
│   │   ├── resume.py               # Resume, AtsResult
│   │   ├── skill.py                # Skill, SkillAlias, SkillPrerequisite, ProfileSkill
│   │   ├── role.py                 # CareerRole, RoleSkill
│   │   ├── skill_gap.py            # SkillGapReport, SkillGapItem
│   │   └── learning.py             # LearningResource, ResourceSkill, LearningPath, LearningStep, StepResource
│   ├── schemas/                    # Pydantic v2 response/request models = frontend types.ts
│   │   ├── profile.py  resume.py  skill.py  role.py  skill_gap.py  learning.py
│   ├── api/
│   │   ├── profiles.py             # /profiles, /profiles/{id}, /profiles/{id}/skills
│   │   ├── roles.py                # /roles
│   │   ├── resume.py               # /profiles/{id}/resume, /profiles/{id}/resume/analysis
│   │   ├── skill_gap.py            # /profiles/{id}/skill-gap
│   │   └── learning_path.py        # /profiles/{id}/learning-path
│   ├── nlp/                        # shared AI layer (SRDS Table 5.4: SkillExtractor, SkillNormalizer, EmbeddingService)
│   │   ├── embedding_service.py
│   │   ├── skill_dictionary.py     # in-memory dictionary + alias index + skill embeddings, built at startup
│   │   ├── skill_extractor.py
│   │   └── skill_normalizer.py
│   └── services/
│       ├── profile_service.py
│       ├── resume_analyzer/
│       │   ├── validator.py        # Table 5.16
│       │   ├── text_extractor.py   # PyMuPDF / python-docx
│       │   ├── sections.py         # section detection
│       │   ├── ats_scorer.py       # Algorithm 5.1, Table 5.15
│       │   └── service.py          # ResumeAnalyzerService (orchestrates)
│       ├── skill_gap_service.py    # Algorithm 5.2, Table 5.17
│       └── learning_path/
│           ├── sequencer.py        # prerequisites, levels, cycle handling (Algorithm 5.5)
│           ├── relevance_scorer.py # Algorithm 5.4
│           └── service.py          # LearningPathService
├── data/seed/
│   ├── skills.json  roles.json  prerequisites.json  resources.json
├── scripts/
│   ├── seed_db.py                  # create tables + load seed files (idempotent)
│   ├── check_models.py             # Phase 0 environment check
│   └── make_sample_resumes.py      # generates tests/fixtures/resumes/*.pdf|docx
├── storage/uploads/                # temp resume files (gitignored, never served)
├── tests/
│   ├── conftest.py                 # test DB, client, seeded data, fake token
│   ├── fixtures/resumes/
│   ├── test_validator.py  test_text_extractor.py  test_normalizer.py  test_ats_scorer.py
│   ├── test_skill_gap.py  test_sequencer.py  test_relevance.py
│   └── test_api_*.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## 2. Configuration (`app/config.py`)

Settings from `.env` (pydantic-settings):
`DATABASE_URL=sqlite:///./skillforge.db`, `CORS_ORIGINS=http://localhost:5173`, `UPLOAD_DIR=storage/uploads`, `MAX_UPLOAD_MB=5`, `EMBEDDING_MODEL=all-MiniLM-L6-v2`, `SPACY_MODEL=en_core_web_sm`, `CONFIG_VERSION=v1`.

`ScoringConfig` (SRDS 4.3.3: settings in configuration, not in code). Starting values:

| Setting | Value | Used by |
|---|---|---|
| `ATS_WEIGHTS` | sections 0.20, contact 0.15, structure 0.20, readability 0.20, content 0.25 | Resume |
| `ATS_LOW_SCORE` (criterion gets a suggestion below this) | 0.75 | Resume |
| `MIN_WORDS` | 50 | Resume |
| `T_SKILL_MATCH` | 0.80 | Resume |
| `T_FLAG_MIN` (below this a candidate is dropped, between this and T_SKILL_MATCH it is flagged) | 0.55 | Resume |
| `T_PARTIAL` | ~~0.65~~ **0.55** (calibrated in Phase 4) | Skill gap |
| `ALPHA` | 0.6 | Skill gap |
| `IMPORTANCE_SCALE` | required 1.0, preferred 0.6, bonus 0.3 (also high 1.0, medium 0.6, low 0.3) | Skill gap |
| `PRIORITY_CUTOFFS` | high ≥ 0.6, medium ≥ 0.3, else low | Skill gap |
| `RELEVANCE_WEIGHTS` | c1 0.4, c2 0.3, c3 0.3 | Learning path |
| `RELEVANCE_THRESHOLD` | 0.65 | Learning path |
| `MAX_RESOURCES` | 3 | Learning path |
| `HOURS_PER_WEEK` | 8 (weeks = ceil(sum of kept resource hours / 8), min 1; 2 if no hours known) | Learning path |

---

## 3. API contract (must match the frontend)

Base path `/api`. Every request carries `X-Session-Token` (and `Authorization: Bearer <same token>`). Errors: `{"detail": "<plain message>"}`, no stack traces (NFR-S07).

| Method | Path | Request | Response (type in `types.ts`) |
|---|---|---|---|
| POST | `/profiles` | optional partial `Profile` | `Profile`. Stores `sha256(token)` as `session_token_hash` |
| GET | `/profiles/{id}` | — | `{profile: Profile, education: ProfileEducation[], experience: ProfileExperience[], projects: ProfileProject[], skills: ProfileSkill[]}` |
| PUT | `/profiles/{id}` | partial `Profile` (`career_goal`, `academic_background`, `interests`) | `Profile` |
| DELETE | `/profiles/{id}` | — | `{success: true, message}`. Deletes all rows **and** stored files (FR-08, NFR-S04) |
| POST | `/profiles/{id}/resume` | multipart field `file` | `{resume_id, message, file_name}` |
| POST | `/profiles/{id}/resume/analysis` | — | `{ats_result: AtsResult, extracted_skills: ProfileSkill[]}` |
| GET | `/profiles/{id}/resume/analysis` | — | `AtsResult`; **404** if no analysed resume |
| GET | `/profiles/{id}/skills` | — | `ProfileSkill[]` |
| PUT | `/profiles/{id}/skills` | `{skills: ProfileSkill[]}` | `ProfileSkill[]` (full replace; keeps `original_name` evidence, FR-06) |
| GET | `/roles` | — | `CareerRole[]` (with `required_skills_count`) |
| POST | `/profiles/{id}/skill-gap` | `{role_id}` | `SkillGapReport` |
| POST | `/profiles/{id}/learning-path` | `{role_id}` | `LearningPath` |

Ownership (NFR-S12): for every `/profiles/{id}/...` route, `sha256(header token) == profile.session_token_hash`, else **404** "Profile not found" (don't reveal that it exists). Unknown profile → 404 (the frontend recreates the profile on 404).

Status codes: 400 invalid input, 404 not found/not owned, 413 file too large, 415 unsupported type, 422 unreadable or too little text (message suggests adding skills by hand), 500 with a generic message.

---

## 4. Data model (SRDS 5.3.2)

Use string ids with prefixes like the frontend mocks (`prof_`, `res_`, `ats_`, `ps_`, `sk_`, `role_`, `rep_`, `item_`, `path_`, `step_`, `lr_`) generated from `uuid4().hex[:12]`.

- `profile`: profile_id, session_token_hash, academic_background, career_goal, interests (JSON list), created_at, updated_at
- `profile_education`, `profile_experience`, `profile_project` (+ `source` resume|user, project `skills` JSON)
- `resume`: resume_id, profile_id, file_name, file_type, file_size, upload_date, processing_status (pending|processing|completed|failed), stored_path, extracted_text (cleared after analysis, NFR-S09)
- `ats_result`: ats_id, resume_id, total_score, criteria_scores (JSON), suggestions (JSON), config_version, created_at
- `skill`: skill_id, name, category, description, topics (JSON); `skill_alias`: alias_id, skill_id, alias_text (normalized, unique)
- `skill_prerequisite`: skill_id, prerequisite_skill_id
- `profile_skill`: profile_skill_id, profile_id, skill_id (nullable for flagged terms), skill_name, original_name (FR-06 evidence), category, source (resume|user|both), section_found, confidence, confirmed_by_user, flagged_reason
- `career_role`: role_id, title, category, description; `role_skill`: role_id, skill_id, importance_level, posting_frequency (nullable)
- `skill_gap_report` (+ summary fields, market_data_used, config_version), `skill_gap_item`
- `learning_resource`: resource_id, title, description, url, resource_type, source, topics (JSON), estimated_hours; `resource_skill`
- `learning_path`, `learning_step` (+ estimated_duration_weeks, prerequisite_for, no_resources_found), `step_resource` (relevance_score, rank)

---

## 5. Seed data formats (`data/seed/`)

`skills.json` (~150 skills across frontend, backend, data, ai_ml, cloud, devops, mobile, security, soft_skills, other):
```json
[{"skill_id": "sk_python", "name": "Python", "category": "backend",
  "description": "General-purpose programming language used for web backends, data and AI.",
  "topics": ["programming", "scripting"], "aliases": ["python3", "py", "python 3"]}]
```
`roles.json`: exactly these ids, which the frontend uses: `role_fullstack_ai`, `role_ml_engineer`, `role_cloud_devops`, `role_data_scientist`, `role_frontend_architect`. Titles, categories and descriptions as in `skillforge-frontend/src/API_Client/mockData.ts` `MOCK_CAREER_ROLES`.
```json
[{"role_id": "role_ml_engineer", "title": "Machine Learning Engineer", "category": "AI & Data",
  "description": "...", "skills": [{"skill_id": "sk_python", "importance_level": "required"}]}]
```
`prerequisites.json`: `[{"skill_id": "sk_pytorch", "requires": ["sk_python", "sk_numpy"]}]`. No cycles (a test checks this; the sequencer still handles cycles).
`resources.json`: 2–4 per skill used by any role; real, free, stable URLs (official docs, freeCodeCamp, MDN, university courses). No made-up links.
```json
[{"resource_id": "lr_python_tutorial", "title": "The Python Tutorial", "description": "...",
  "url": "https://docs.python.org/3/tutorial/", "resource_type": "documentation", "source": "Python.org",
  "topics": ["programming"], "skills": ["sk_python"], "estimated_hours": 10}]
```
Add `data/seed/REVIEW.md` listing every resource URL with a checkbox for the human review.

---

## Phase 0 — Environment check

- [x] Decide Python: run `py -0p`. Create the venv with 3.14 first:
  `py -3.14 -m venv .venv`, then `pip install -r requirements.txt` and `python -m spacy download en_core_web_sm`.
- [x] If spaCy or torch / sentence-transformers fail to install or import on 3.14: **ask the user** to install Python 3.12 from python.org (installing software needs their OK), then recreate the venv with `py -3.12`. *Not needed: everything installed and imports on 3.14.2.*
- [x] `requirements.txt` (pin versions after a working install): fastapi, uvicorn[standard], sqlalchemy>=2, pydantic>=2, pydantic-settings, python-multipart, pymupdf, python-docx, spacy, sentence-transformers, numpy, reportlab (sample resumes), pytest, httpx.
- [x] `scripts/check_models.py`: loads spaCy and the embedding model, prints the cosine similarity of "PostgreSQL" vs "MySQL" and "PostgreSQL" vs "Painting".

**Check:** `python scripts/check_models.py` prints both similarities, the first clearly higher. Note the model load time.

## Phase 1 — Skeleton, database, profiles, roles

- [x] `config.py`, `db.py`, `errors.py`, `security.py` as above. CORS from `CORS_ORIGINS`, allowing headers `X-Session-Token`, `Authorization`, `Content-Type`.
- [x] All ORM models (Section 4); `Base.metadata.create_all` on startup for now.
- [x] Profile endpoints, `/profiles/{id}/skills` GET/PUT, `/roles` GET (empty list until Phase 2).
- [x] `GET /api/health` → `{status: "ok", models_loaded: bool}`.
- [x] README: setup, run `uvicorn app.main:app --reload --port 8000`, test.
- [x] Tests: create/get/update/delete profile; wrong token → 404; unknown id → 404.

**Check:** `pytest` passes. With the server running, `curl` creates a profile and reads it back with the same token; another token gets 404.

## Phase 2 — Seed data

- [x] Draft `skills.json`, `roles.json` (10–15 skills per role, mixing required/preferred/bonus), `prerequisites.json`, `resources.json`, `REVIEW.md`.
- [x] `scripts/seed_db.py`: idempotent upsert; validates that every referenced skill_id exists and that there are no prerequisite cycles; prints counts.
- [x] `nlp/skill_dictionary.py`: on startup loads skills + aliases into memory, builds the normalized alias index and pre-computes one embedding per skill (name + description).
- [x] Tests: seed loads twice without duplicates; every role skill and resource skill exists; no cycles.

**Check:** `python scripts/seed_db.py` prints counts; `GET /api/roles` returns the 5 roles with `required_skills_count`.

## Phase 3 — Resume Analyzer (SRDS 2.3.1, FR-09–21, 5.4.2, 5.6.1–5.6.3, Tables 5.15–5.16)

- [x] `validator.py` (Table 5.16): rule 1 extension in {pdf, docx} **and** file signature (`%PDF-` or a zip containing `word/document.xml`) → 415; rule 2 size → 413; rule 3 cannot open/encrypted → 422; rule 4 fewer than `MIN_WORDS` → accept upload, analysis returns 422 "too little readable text, please add your skills on the Profile page"; rule 5 ok.
- [x] `text_extractor.py`: PyMuPDF (`page.get_text("text")`, keep line breaks) / python-docx (paragraphs + tables). Cleanup: join hyphen line breaks, collapse spaces, drop lines repeated on every page.
- [x] `sections.py`: detect headings (case-insensitive, short lines) for summary, skills, experience, education, projects, certifications, contact (header area). Return `{section: text}` + list of headings found.
- [x] `skill_extractor.py`: spaCy PhraseMatcher (attr=LOWER) over all names and aliases; plus noun chunks / proper nouns from the skills section as extra candidates. Record the section of each hit.
- [x] `skill_normalizer.py` (5.6.2): normalize text (lowercase, strip punctuation and version numbers like "Python 3.11" → "python") → exact alias match (confidence 1.0) → else embedding similarity to dictionary skills: ≥ `T_SKILL_MATCH` mapped (confidence = sim); between `T_FLAG_MIN` and `T_SKILL_MATCH` flagged (`confirmed_by_user=false`, `flagged_reason` in plain words, e.g. "We think this might be Kubernetes"); below dropped. Deduplicate by skill_id, keep the highest confidence. Exact matches are `confirmed_by_user=true`.
- [x] `ats_scorer.py` (Alg. 5.1, Table 5.15): each criterion = passed checks / total checks.
  - sections: skills, experience-or-projects, education, contact found (4 checks)
  - contact: name-like first line, email regex, phone regex, link (linkedin/github/portfolio) (4)
  - structure: extracted text ≥ 80% of characters are printable words; ≥ 3 standard headings; dates in one consistent format; no page with almost no text (image-only) (4)
  - readability: bullet points used; average sentence ≤ 25 words; no paragraph > 80 words; total length 300–1200 words (4)
  - content: skills section exists; ≥ 5 recognised skills; experience/project entries have dates; ≥ 1 number or % in experience/projects (4)
  - total = round(100 × Σ w·s). One suggestion per criterion below `ATS_LOW_SCORE` naming the failed checks in plain words, severity high (< 0.5) / medium (< 0.75) / low.
- [x] `service.py` + routes: upload saves the file under `UPLOAD_DIR/<profile_id>/`, status pending. Analysis: extract → sections → skills → score → save `AtsResult` → **merge skills** into `profile_skill` (new resume skills added with source resume; a skill already added by the user becomes source both; skills the user edited or removed earlier are not brought back) → also save detected education/experience/projects (source resume) → delete the stored file and clear `extracted_text` (NFR-S04/S09) → status completed. Return `{ats_result, extracted_skills}`.
- [x] `scripts/make_sample_resumes.py`: 6 fictional resumes in `tests/fixtures/resumes/`: strong PDF, weak PDF (no sections, no contact), DOCX, scanned-like PDF (almost no text), a `.txt` renamed to `.pdf`, and an oversized file generated in the test.
- [x] Tests: each Table 5.16 rule; normalizer cases ("ReactJS" → React, "Postgres" → PostgreSQL, "Python 3.11" → Python, an unknown term is flagged or dropped); ATS score of the strong resume > weak resume; criterion scores in [0, 100]; analysis timing < 30 s (NFR-P03).

**Check:** `pytest` passes; posting the strong sample resume through the API returns a score and ≥ 8 skills; the uploaded file no longer exists on disk afterwards.

## Phase 4 — Skill Gap Analyzer (SRDS 2.3.2, FR-22–31, 5.4.3, 5.6.4, Table 5.17)

- [x] `skill_gap_service.py` implementing Algorithm 5.2 exactly:
  - user skills = confirmed `profile_skill` rows with a `skill_id` (flagged ones are not used until confirmed)
  - per required skill: exact skill_id match → matched (similarity 1.0, `matched_with_skill` = name); else max cosine vs user skills (pre-computed embeddings) → ≥ `T_PARTIAL` partial (record `matched_with_skill`), else missing
  - Importance = `ALPHA × I_role + (1 − ALPHA) × F` when `posting_frequency` exists, else `I_role`; severity 1 (missing) / 1 − sim (partial); priority_score = importance × severity; band with `PRIORITY_CUTOFFS`
  - summary: total_required, matched/partial/missing counts, match_percentage = (matched + 0.5 × partial) / total × 100, rounded to 1 decimal
  - `market_data_used=false`, `market_insights=[]` until the Job Market module exists (FR-30)
  - items ordered: gaps by priority_score desc, then matched
- [x] Route `POST /profiles/{id}/skill-gap` `{role_id}`; unknown role → 404; save report + items; return `SkillGapReport`.
- [x] Tests (Table 5.17): exact → matched; similar → partial with severity 1 − sim; unrelated → missing; priority ordering; no-skills profile → all missing; importance falls back to I_role when no posting data; < 10 s (NFR-P04).

**Check:** `pytest` passes; for a profile with the strong sample resume, `role_fullstack_ai` shows a mix of all three statuses.

## Phase 5 — Learning Path Generator (SRDS 2.3.4, FR-43–52, 5.4.5, 5.6.6, Alg. 5.4–5.5)

- [x] `sequencer.py`: targets = partial + missing items; add missing prerequisites recursively (user lacks them, not already targets) with `added_as_prerequisite=true` and `prerequisite_for` = the skill that needed it; level = longest prerequisite chain within the set (DFS with memo); on a cycle, drop the edge into the lowest-priority skill and continue; order by (level asc, priority_score desc). Added prerequisites use the priority of the skill that needed them.
- [x] `relevance_scorer.py` (Alg. 5.4): skip resources without a title plus at least one of description/topics/skills; covered = 1 if the skill is in the resource skills else max similarity to them (0 if none); text = cosine(skill name + description, resource title + description), clipped to [0, 1]; topic = |resource topics ∩ skill topics| / |skill topics| (0 if the skill has no topics); relevance = c1·covered + c2·text + c3·topic.
- [x] Candidates per skill: resources whose skills include the skill, plus the top 10 others by text similarity.
- [x] `service.py`: use the latest skill gap report for (profile, role), or create one; keep resources ≥ `RELEVANCE_THRESHOLD`, top `MAX_RESOURCES` with `relevance_score`; empty → `no_resources_found=true`; `reason` in plain words ("Missing for Machine Learning Engineer, high priority" / "Needed before PyTorch"); weeks per step from `HOURS_PER_WEEK`; `total_estimated_weeks` = sum; save path, steps and step_resources.
- [x] Route `POST /profiles/{id}/learning-path` `{role_id}` → `LearningPath`.
- [x] Tests: prerequisite added and placed before its dependant; a cycle in test data doesn't crash and is broken at the lowest-priority skill; same-level ordering by priority; irrelevant resource filtered out; no-resource step flagged; < 15 s (NFR-P06).

**Check:** `pytest` passes; the API returns ordered steps where every step's prerequisites come earlier.

## Phase 6 — Connect the frontend

- [x] `skillforge-frontend/.env`: add `VITE_LIVE_MODULES=profile,resume,gaps,learning`; set `VITE_USE_MOCK=false`.
- [x] `src/API_Client/client.ts`: add `export type ModuleId = 'profile' | 'resume' | 'gaps' | 'learning' | 'recommendations' | 'portfolio' | 'market'` and `isModuleLive(m)`: false when the global "Example data" switch is on; otherwise true only if `m` is in `VITE_LIVE_MODULES` (unset = all live).
- [x] `src/API_Client/skillforgeApi.ts`: replace each `if (isMockMode())` with `if (!isModuleLive('<module>'))`. Mapping: profile/skills/roles → `profile`; upload/analyze/getResumeAnalysis → `resume`; createSkillGapReport → `gaps`; getLearningPath → `learning`; getCareerRecommendations → `recommendations`; getPortfolioGuidance → `portfolio`; market functions → `market`.
- [x] Profile ids: a mock-module profile id must never be sent to the server. Profile is live whenever any module is live, so this holds; add a comment saying so.
- [x] New `src/Components/Common/ExampleDataNote.tsx`: small zinc note "This page shows example data. This part of SkillForge is still being built." Show it on Careers, Portfolio and Job market when their module isn't live (and not when the global switch is on, since then everything is example data).
- [x] The "Example data" header switch keeps working as "everything on example data".
- [x] **Reorder the frontend to the system flow** (see "System flow" above). *Done early on 2026-11-29, before the backend; career choice uses `chooseCareer()` and flags `career_chosen` / `market_visited` in localStorage (`getJourneyFlag`/`setJourneyFlag` in client.ts):*
  - `Components/Layout/AppShell.tsx` `NAV_ITEMS`: My journey, Resume, Skills, Skill gaps, Careers, Learning plan, Portfolio, Job market (rename "Profile & skills" to "Skills").
  - `utils/journey.ts` `JOURNEY_STEPS`: 7 steps in flow order. Done when: 1 `atsResult`; 2 skills exist and none unconfirmed; 3 `skillGapReport` exists; 4 `roleChosen`; 5 learning path for the selected role; 6 `portfolioGuidance`; 7 the Job market page has been opened (new `marketVisited` flag in `ProfileContext`, saved in localStorage per mode, cleared by `clearSession()`). `stepForPage` no longer maps `learning` to the gaps step.
  - `Components/Journey/JourneySteps.tsx`: grid `grid-cols-1 sm:grid-cols-4 lg:grid-cols-7`; numbers 01–07. `DashboardPage` heading "of 7 steps".
  - Every journey page eyebrow becomes "Step N of 7" in the new order (Resume 1, Skills 2, Skill gaps 3, Careers 4, Learning plan 5, Portfolio 6, Job market 7).
  - `StepFooter` targets follow the flow: Resume → Skills, Skills → Skill gaps, Skill gaps → Careers ("Compare careers"), Careers → Learning plan (choosing a career goes to the learning plan, not back to gaps), Learning plan → Portfolio, Portfolio → Job market. Job market ends with a link back to My journey.
  - `RecommendationsPage` "Choose this career" sets the role then navigates to `learning`; the card's second button becomes "See skill gaps".
  - Update `CLAUDE.md` §8–§9 (journey, nav, page table) to the new order.
- [x] Run both servers and walk the whole flow (*API level: the frontend's request sequence was replayed against the live backend with the browser Origin; the visual browser walk-through is for the user to confirm*): upload a sample resume → review skills → skill gaps (live, for the career goal's role) → choose a career (example data) → learning plan (live, for the chosen career) → portfolio (example data) → job market (example data).

**Check:** frontend `npm run build` and `npm run lint` pass; in the browser the nav and journey follow Resume → Skills → Skill gaps → Careers → Learning plan → Portfolio → Job market; Resume, Skills, Skill gaps and Learning plan show server data (verify in the network tab: requests go to `localhost:8000`); Careers/Portfolio/Job market show the example-data note; after choosing a different career, the learning plan is for that career; no console errors.

## Phase 7 — Finish

- [x] Backend README: requirements, setup, seed, run, test, configuration table, API table.
- [x] Root `CLAUDE.md`: add the backend section (folder map, commands, API, config, seed data), update §13/§14 (FR-06 now modelled via `original_name`; FR-12/19 data now real), change log.
- [x] `.gitignore`: `.venv/`, `*.db`, `storage/uploads/*`, `__pycache__/`.
- [x] Hand-off list for the team: seed data to review (`data/seed/REVIEW.md`), settings to tune during evaluation (`ScoringConfig`), ER-08 (skill extraction precision/recall) and ER-09 (resource relevance vs manual judgement) still to do.

**Check:** a fresh clone can follow the README from zero to a running backend + frontend.

## Accounts and login (FR-02, UC-13, SRDS 5.3.1) — decided 2026-12-01

The user asked for real-website login: the landing page is public with **Log in / Sign up** buttons; every other page needs an account. Each account owns one profile (resume, skills, reports, plans). Admin panel: **later**, after the remaining modules.

Decisions: email + password (no Google login, no password reset for now — needs an email service); passwords stored only as salted **scrypt** hashes (Python standard library, no new dependency); login gives a random token, only its sha256 is stored (`auth_session` table), so logout really ends it; "Remember me" = 30 days, otherwise 24 h and the browser keeps the token only for the tab session; 5 wrong passwords for one email within 15 min → 429; one profile per account (created at sign-up); deleting the account deletes everything. **Every module endpoint, now and later, takes the profile through `get_owned_profile`** (which now checks the logged-in account) so new modules are protected automatically. Example-data mode keeps a pretend login so demos work without the server.

### Phase A1 — Backend accounts

- [x] `user_account` (account_id, name, email unique lower-case, password_hash, created_at, last_login_at) and `auth_session` (session_id, account_id, token_hash unique, created_at, expires_at); `profile.account_id` (unique FK, cascade) replaces `profile.session_token_hash`.
- [x] `app/passwords.py` (scrypt hash/verify), `app/services/auth_service.py` (validation with plain messages, register, login + attempt limit, sessions, logout, delete account), `app/api/auth.py`: POST `/auth/register` (201), POST `/auth/login`, POST `/auth/logout`, GET `/auth/me`, DELETE `/auth/account`.
- [x] `security.py`: `get_current_account` (unknown/expired token → 401 "Please log in again"), `get_owned_profile` checks `profile.account_id`.
- [x] Tests: register/login/logout/me/delete, duplicate email 409, wrong password 401 (same message as unknown email), weak password / bad email 400, expired session 401, attempt limit 429, other account → 404 everywhere, password never returned or stored in plain text. Existing tests use two test accounts.
- [x] Delete the dev `skillforge.db` and re-seed (schema changed, no migrations).

### Phase A2 — Frontend login

- [x] API: `register`, `login`, `logout`, `getMe`, `deleteAccount` (mock + live); token in localStorage (remember me) or sessionStorage.
- [x] Context: `account`, `authReady`, auth actions; profile loads only after login.
- [x] Pages `login` and `signup` (same design language); header Log in / Sign up or account menu (name, Log out); landing buttons go to sign up when logged out.
- [x] Gate: every page except landing/login/signup sends a logged-out user to Log in and back afterwards.
- [x] Before a resume (or hand-added skills) exists, result pages show "Upload your resume to see …" with buttons Upload my resume / Add skills by hand; Job market stays open to any signed-in user.
- [x] Profile page: "Delete my account".
- [x] Build + lint; walk the flow against the live backend (requests replayed with curl; visual browser walk-through by the user).

---

## UI refresh before the remaining modules — decided 2026-12-01

The user's list of changes to make before moving on to Career Recommendation, Portfolio and Job Market. One session per phase.

Decisions (user, 2026-12-01):
- **Accent colour: orange-600 `#EA580C`** (warm, close to CVPilot's orange) for primary buttons, progress bars, the active nav item and highlights. Everything else stays zinc. This replaces the 2025-11-25 rule "primary = zinc-900". Status colours stay meaningful and distinct from the accent: missing = red, **partly there = a lighter, softer amber** (so it isn't confused with the orange accent), have = green.
- **Guest first:** "Get started" opens the dashboard straight away; the app quietly creates a **guest account** in the background (no email/password). The sidebar offers "Sign up to save your progress"; signing up turns the guest account into a normal one and **keeps its data**. Log in stays for returning users. The backend's login rules (Phase A1) stay as they are.
- **Hero illustration:** a design job done in Canva by the user or a teammate; Claude puts the exported image in.

### Phase U1 — Quick fixes

- [x] New favicon (SkillForge mark in the accent colour; SVG + PNG fallback).
- [x] Page title without the long dash (e.g. "SkillForge AI | Career guidance", or per page "Skill gaps | SkillForge").
- [x] Resume page: once a resume is analysed, replace the big upload box with a small "Upload a new resume" button (opens the file picker; same checks).
- [x] Accent colour: `--sf-accent` tokens (light + dark) mapped in `@theme`; use it for primary buttons, progress bars, active nav, journey bars, score ring and highlights; soften the "partly there" amber; check contrast (white text on `#EA580C` is fine for large/bold text; use orange-700 `#C2410C` for small text on white if needed).
- [x] Build + lint; check light + dark.

### Phase U2 — Sidebar layout and guest accounts

- [x] Backend: `POST /auth/guest` → guest account (`is_guest`, no email/password) + profile + token (remember-me length); `POST /auth/upgrade` (logged-in guest sets name, email, password → normal account, same profile and data); guests can't log in with a password; tests.
- [x] Frontend: left sidebar replaces the top header: logo, links in journey order, theme switch, example-data switch, account area at the bottom (guest: "Sign up to save your progress" + Log in; member: name + Log out). Collapses to a top bar with a menu button on phones.
- [x] Landing page separate from the app (no sidebar, its own simple top bar). "Get started" → creates a guest if not logged in → dashboard. Login gate removed: app pages create a guest when there is no login.
- [x] Sign up page also works as "save your progress" for a guest (upgrade instead of register).
- [x] Build + lint + backend tests; walk the flow.

### Phase U3 — Landing page rebuild (one or two sessions)

- [x] Rebuild like CVPilot: hero (with the Canva illustration once it exists; placeholder until then: `HeroPreview`, an HTML preview of results marked "Example"), "Why you need SkillForge" section, steps, a richer "How it works", FAQ (accessible accordion), photo call-to-action, footer.
- [x] Keep the design language (§11 of CLAUDE.md) apart from the new accent colour; plain language; no spec labels.
- [x] Build + lint (phone/wide and light/dark check by the user).
- [x] Canva hero illustration (media MAHcgcTsqnQ: student climbing steps to a briefcase and flag, zinc + orange, no text): exported through a wrapper Canva design (DAHci_PU6Q0) at 1600×1205 and saved as `public/hero-illustration.webp` (23 KB; the PNG was 940 KB). `LandingPage` shows it, falling back to `HeroPreview` if it fails to load.

---

## Not in this plan (later)

AI Portfolio Advisor, Job Market Analytics dashboard (regions, trends, scheduled updates), evaluation tooling (ER-01–12), admin panel (after the remaining modules; for the Developer/Evaluator actor), optional forecasting (FR-72), PostgreSQL switch + Alembic migrations, deployment/HTTPS. (Career Recommendation and the job-post data for the skill gap moved into "Internal evaluation round" below.)

---

## Review of the team's fix board + LLM decision (2026-12-02)

Board: Excalidraw https://excalidraw.com/#json=Ti94asnyes62o0SA6dJF3,Er76QM7xlLAvN-WNAIcOLA (team notes; screenshots are not in the share link).

Done: favicon, left vertical nav, separate landing page, upload box hidden after one resume, upload button, Canva hero, "Why you need our platform", steps, "How it works" rows, FAQ above CTA, CTA.

Still open (fix list, to plan together before the next phase):
- [x] `localhost` adds up to ~2 s per API call on this machine (IPv6 tried first, uvicorn IPv4 only) — fixed in Phase E0 (frontend uses 127.0.0.1).
- [x] (Phase E0) Long dashes in visible text: "—" placeholders on My journey (4) + SkillGapTable (1), mock project title; "–" in date ranges on the Skills page. (Backend dashes are resume-parsing regexes — keep.)
- [ ] "Swap positions" note on the landing page — waiting for the user to say which two sections.
- [ ] More colour / theme rework (user: the most important part; after the fixes).

**LLM decision (user agreed with Claude's recommendation):** add an LLM in a few places only, keep the current spaCy + embedding pipeline and SRDS algorithms as the base. Order:
1. AI Portfolio Advisor writes the intro, pitch and project text from the student's real data.
2. Resume skills: second check on flagged/unsure skills and missed skills (user still confirms).
3. Short "why this career / why this resource" explanations; resources still chosen from our own DB (no invented links).
No learning-path agent for now (embedding search over the resource DB already does this). roadmap.sh: check its content licence before scraping; use as a topic list unless allowed.
Every LLM feature needs a fallback (no key / no internet → app works as now). Changes the privacy wording (resume text goes to an outside API). Model choice, cost and privacy text to be planned in the next phase.

---

## Internal evaluation round — decided 2026-12-02

Source: the team's document "SkillForge AI — Module-wise Features and Development Plan" (shared 2026-12-02). Its **Phase 1 (current semester, internal evaluation) = Resume Analyzer, Skill Gap Analyzer, Career Recommendation Engine**; Learning Path, Portfolio and Job Market are its Phase 2 (eighth semester). The user limited this round to: **UI animations, improvements to the finished modules, the job-post data for the skill gap, and the Career Recommendation Engine.** Everything else in the team document waits until it is needed.

Decisions:
- **Modules this round:** Resume Analyzer and Skill Gap Analyzer (improve), **Career Recommendation Engine (build, SRDS Algorithm 5.3)**. The Learning Path Generator is already built and **stays live** as a bonus. **AI Portfolio Advisor and Job Market** stay visible in the app but show a clear **"Coming in the next phase"** screen instead of example data (team document: "visible … functionality restricted").
- **Job-post data ("buffer data"):** the team document says to start with a **synthetic job dataset made with Claude** and add real sources later. Rules: (1) it is always called **sample job data** in the app, the README and the report, never presented as real market data; (2) it uses a **source-neutral format** with a `data_source` record (name, type, licence note, collection date: FR-60), so a real public dataset can replace it later by changing data only, not code; (3) **recommended before the final evaluation: swap in a real public dataset** (licence checked). Never use leaked or other people's API keys.
- **No LLM in this round.** The 2026-12-02 LLM decision (Portfolio text, second check on unsure skills, explanations) stays for later. Explanations this round are built from the real factor scores (template text).
- **Animations show real work only.** The resume "AI agents" animation plays back the real analysis stages with real counts; it never pretends processing takes longer than it does beyond a short, readable playback; it can be skipped and respects `prefers-reduced-motion`. Inspired by saai.pro, not copied.
- **Roles:** the seed check (`app/seed.py` `FRONTEND_ROLE_IDS`) currently allows exactly the 5 frontend roles. Phase E4 widens it to **10 roles** so recommendations have a real choice.
- Learning-path upgrades from the team document (roadmap.sh-style visual, progress tracking, API resources) are **later**.

Order: one phase per session, in order. Each phase ends with build/lint/tests, CLAUDE.md + change log, and a Progress log line here.

### Phase E0 — Open fixes from the fix board

- [x] Frontend `.env` / `.env.example`, README, SETUP_GUIDE: use `http://127.0.0.1:8001/api` (or make uvicorn listen on both IPv4 and IPv6) so requests no longer wait ~2 s for `localhost`. Measure before/after.
- [x] Remove long dashes from visible text: "—" placeholders on My journey and SkillGapTable (use "Not yet" / "–" alternatives in plain words), mock project title, "–" in Skills page date ranges ("2022 to 2024"). Keep regex dashes in backend parsing.
- [ ] (waiting for the user) "Swap positions" on the landing page only if the user has said which sections; otherwise leave it and note it.

**Check:** build + lint; a request from the frontend to the API takes milliseconds, not seconds (network tab or timing log).

### Phase E1 — Resume Analyzer: honest extraction + processing animation

- [x] **Negation / intent:** skills mentioned as not known or only planned ("no experience with Java", "not familiar with", "currently learning Docker", "planning to learn", "want to learn", "would like to learn") are **not** added as skills. Check a small window of words before the match in the same sentence. Tests for each phrase plus normal sentences that must still match ("experience with Java"). Team document rule: only skills the resume supports.
- [x] **Real stages in the response:** `POST /resume/analysis` returns an extra `stages` list: `[{key, label, ms, detail}]` for: reading the file, finding sections, extracting skills, matching to the skill list, scoring the resume, saving. `detail` holds real numbers ("2 pages", "6 sections", "31 terms found", "26 skills matched, 3 need review", "score 82"). Update `types.ts` and the mock (mock stages use believable fixed numbers and are marked as example).
- [x] **"AI agents" processing view** replacing the spinner on the Resume page: one small animated agent (icon + label) per stage, each lights up in order, shows its real `detail`, then hands over to the next (connecting line / moving dot). Playback: at least ~350 ms per stage so it can be read, total ≤ ~3 s, then results. "Skip" button. While the real request is still running, the current agent shows an honest "working…" state (no fake progress percentages). `prefers-reduced-motion`: show the stage list without movement.
- [x] Animation tech: CSS/Tailwind transitions first. Add `motion` (Motion for React) only if CSS can't do it cleanly; record the choice in CLAUDE.md §4.
- [x] Tests (backend: stages present, counts match the result); build + lint; check light + dark + phone width (visual check left to the user: no browser tool).

**Check:** a sample resume shows the agent sequence with the same numbers as the results below it; "no experience with X" resumes don't get X.

### Phase E2 — Job-post data for the skill gap (sample data, real format)

- [x] Tables (SRDS Table 5.9): `data_source` (source_id, name, type `synthetic|dataset|api|manual`, licence_note, collected_at, record_count), `job_posting` (posting_id, source_id, title, role_id nullable, company (fictional for sample data), location, posted_at, description, extracted skill ids JSON).
- [x] **Sample dataset** `data/jobs/sample_job_posts.json`: ~900–1000 posts written for this project, spread over the 10 roles of Phase E4 (at least 60 per role), realistic titles and descriptions, required + "nice to have" parts, posting dates spread over 12 months, locations (Islamabad/Rawalpindi, Lahore, Karachi, Remote, a few others). Clearly fictional companies. A `README.md` in `data/jobs/` says it is synthetic, how it was made, and that it is not market evidence.
- [x] `scripts/load_job_posts.py`: validate → store source + posts → map titles to roles (rules in a small JSON file, unmapped posts kept with `role_id` null and counted) → extract skills from each description with the **same** `SkillExtractor` + normalizer as resumes (5.6.2) → remove duplicates → print a data-quality summary (records, duplicates, unmapped, posts with no skills: ER-10 style).
- [x] Aggregates: for each role skill, `posting_frequency` = share of that role's posts mentioning the skill; only when the role has ≥ `MIN_ROLE_POSTS` (config, start 30), else leave it null (FR-71). Also store per-role post counts (for the Career demand factor) and per-skill frequency + simple 6-month vs previous-6-month change (for the skill gap's "what employers ask for" lines).
- [x] Skill gap uses it automatically (`α·I_role + (1−α)·F`); `market_data_used` true when the role has enough posts; `market_insights` filled for gap skills (demand level from frequency, trend from the change, short note) plus up to 5 skills common in the role's posts but not in the role profile (FR-28), labelled as observations.
- [x] Tests: loader counts, role mapping, frequency maths, min-posts rule, gap priority changes with/without data, insights only when enough data.

**Check:** load summary printed; a skill gap report shows `market_data_used: true` and different priorities than without data; nothing in the API calls the data real.

### Phase E3 — Skill Gap Analyzer: paste a job description + visual report

- [x] **Paste a job description:** `POST /profiles/{id}/skill-gap` accepts either `{role_id}` or `{job_description, job_title?}` (20–8000 characters). Skills are extracted with the same extractor; lines/sentences under "nice to have", "preferred", "bonus", "plus" → `preferred`, the rest → `required`. `skill_gap_report.role_id` becomes nullable + new `job_title` and `source` (`role|job_description`) columns (no migrations: delete dev DB + re-seed + reload job posts). No posting frequency for pasted jobs (role importance only). Less than 3 recognised skills → 400 with a plain message. Tests.
- [x] Frontend Skill gaps page: tabs or toggle **"Choose a career" / "Paste a job post"** (textarea with character count, optional job title). Report header shows the job title for pasted jobs.
- [x] **Why line** per gap in the table: e.g. "Required for Data Scientist · in 62% of sample job posts" / "Nice to have in this job post".
- [x] **Source line** under the match card when job data was used: "Priorities also use 1,000 sample job posts (synthetic data for testing)".
- [x] **Visual report:** keep the match card; add a skills-by-category chart (have / partly / missing per category, Plotly, theme colours), and animate the match number and bars in on load (reduced-motion safe).
- [x] Build + lint + tests.

**Check:** pasting a real-looking job post gives a sensible report; the "why" lines show real numbers; light + dark + phone.

### Phase E4 — Career Recommendation Engine: backend (SRDS 2.3.3, FR-32–42, Algorithm 5.3)

- [x] **Roles 5 → 10:** add 5 roles. **Fixed in Phase E2 (the sample job posts already use them):** `role_backend_engineer` (Backend Engineer), `role_mobile_developer` (Mobile App Developer), `role_data_analyst` (Data Analyst), `role_cybersecurity_analyst` (Cybersecurity Analyst), `role_data_engineer` (Data Engineer; replaces the UI/UX-minded Frontend Developer idea, which overlapped the Frontend role, while the dictionary has a full data-engineering set). Then run `scripts/load_job_posts.py --remap`. Role skill lists: start from the skill chances in `scripts/make_sample_job_posts.py` with descriptions, categories and 12–15 skills each; widen `FRONTEND_ROLE_IDS` to the new list; add learning resources so every skill a role needs still has 2–4 (`REVIEW.md` lists the new links; check URLs automatically). Frontend mock roles updated too.
- [x] **Profile inputs** (team document): `experience_level` (student / fresh graduate / 1–3 years / 3+ years) and `preferred_industry` on `profile`; PUT `/profiles/{id}` accepts them.
- [x] `services/recommendation_service.py`, Algorithm 5.3 exactly:
  - SM = importance-weighted share of the role's skills the user has (partial counts half, same matching as the skill gap)
  - SS = cosine(profile text, role description) scaled to 0–1; profile text = confirmed skills + career goal + education background
  - MD = role post count / max role post count, from Phase E2; left out if no job data
  - IA = similarity of interests + preferred industry + career goal to the role title/category/description; left out if the user gave none
  - weights from `ScoringConfig` (start SM 0.40, SS 0.30, MD 0.20, IA 0.10), rescaled over the factors used (FR-39); rank; ties by SM
  - explanation from the real numbers: top matched skills, main missing skills, demand ("in 120 sample job posts"), each factor's contribution, and a note when a factor was left out
- [x] `recommendation_run` + `career_recommendation` tables (SRDS 5.3.2); `POST /profiles/{id}/recommendations` → `CareerRecommendation[]` as in `types.ts` (scores 0–100, nulls for unused factors). 503 while models load; needs at least one confirmed skill (else 400 "add skills first").
- [x] Tests: weights rescale when MD/IA missing, ranking order, explanation mentions real skills, profiles clearly matching one role rank it first (a few hand-made profiles), 404/400 cases, < 10 s (NFR-P05).

**Check:** pytest passes; for the strong sample resume, the top career and its explanation make sense; recommendations differ when interests change.

### Phase E5 — Career Recommendation: frontend + restricted modules

- [x] `VITE_LIVE_MODULES` adds `recommendations`; Careers page uses the real data (sliders still re-order on the page; factors that are `null` show "Not used" with the reason).
- [x] Skills page "About you": experience level + preferred industry fields.
- [x] Recommendation cards: explanation text, factor contributions, "required skills for this career" list (from the role), demand line marked as sample data.
- [x] **Portfolio and Job market → "Coming in the next phase" screen** (short description of what the module will do, no example numbers); nav keeps them with a "Soon" tag; the journey counts only the steps that are available ("You're N of 5 steps in"), showing steps 6–7 as "Coming soon". Remove `ExampleDataNote` where it no longer applies.
- [x] My journey: "Top career fit" uses real data.
- [x] Build + lint; walk Resume → Skills → Skill gaps → Careers → Learning plan against the live backend.

**Check:** the whole Phase 1 flow runs on real results; no example data left on Careers; Portfolio/Job market clearly marked as next phase.

### Phase E6 — Motion and micro-interactions across the app

- [x] Page transitions (short fade/slide between pages), cards that rise slightly on hover, button press feedback, skill chips and gap rows animating in, journey bars filling, number count-ups on My journey and Skill gaps.
- [x] One shared set of durations/easings (tokens in `index.css` or a small `utils/motion.ts`); everything off under `prefers-reduced-motion`.
- [x] Each module keeps its own visual moment within the same design system (team document §8): resume = agents, skill gap = match + category chart, careers = ranked cards with factor bars.
- [x] No layout shift, no animation longer than ~400 ms except the resume agents; check performance on a phone width.

**Check:** build + lint; the user reviews the feel in the browser (Claude records what it could not check).

### Phase E7 — Testing and hand-off for the internal evaluation

- [x] **Edge-case resume set** (`tests/fixtures/edge_resumes/`, generated by script, expected results written **before** running): two-column layout, skills in a table, unusual headings ("Toolbox"), no headings, very short, 6+ pages, image-only, misspellings ("Pyhton", "ReactJS"), negations, everyday words that are skill names (Go, R, Swift, Spring), non-tech resume, mixed English/Urdu. Report pass/fail per case in `HANDOFF.md`; turn real failures into fixes or documented limitations.
- [x] Full backend suite + frontend build/lint; whole-flow walk-through.
- [x] Short **demo script** for the internal evaluation (`SkillForge AI/DEMO.md`): which sample resume, which pasted job post, what to show on each page, and honest answers to "where does the job data come from?" and "where is the AI?".
- [x] README, HANDOFF (sample-data disclosure, limitations), SETUP_GUIDE if setup changed, CLAUDE.md.

**Check:** all tests pass; a teammate can follow DEMO.md start to finish.

---

## Motion round: "someone is building this page" (decided 2026-12-04)

The user watched the E6 result and saw almost no animation (the E6 effects are 0.3 s rises and growing bars). New theme from the saai.pro video: **the app looks like a small design team is building each page live**, like several people working in a design tool. App pages only; the landing page stays as it is.

### Phase M1: page build animation

- [x] One build layer in `AppShell` for every app page (no per-page code): on each page change, and when results arrive (the loader is swapped for the report), every section on screen is "built" in turn: a named cursor moves to its top-left corner and drags out a design-tool selection box (blue outline, corner handles, real width × height label), the section's content appears inside it, and the box lets go.
- [x] Two or three cursors take turns, each with a name tag (Layout, Content, Polish), like collaborators in a design file.
- [x] Page titles are typed in with a caret, then briefly highlighted as if selected (no layout shift; screen readers get the full title at once).
- [x] A small bar at the bottom: "Building this page · 3 of 6" while it runs, then "Page built · Replay" for a few seconds.
- [x] A sidebar switch "Build animation" (saved in the browser) to turn it off; then pages use the calm E6 rise. Reduced motion: no build at all.
- [x] Content stays usable: the overlay never takes clicks, nothing waits on the animation, the whole page is in place in under ~1.6 s.

**Check:** build + lint; frames captured in headless Edge in light, dark and phone width; reduced motion shows the finished page at once.

---

### Phase M2: user feedback on M1 (2026-12-04)

The user asked for all of these in one message; do every one:
- [x] Remove the "Build animation" switch: the animations always play (still off under reduced motion, accessibility).
- [x] Dark theme: a button at the top of the app pages like the one on the landing page, instead of the sidebar switch.
- [x] Add Framer Motion (now published as `motion`, `motion/react`) and use it for the landing page animations.
- [x] Landing page "normal" animations with Motion: hero text and picture come in, sections reveal on scroll, cards come in one after another, how-it-works rows slide in, buttons react to hover/press; reduced motion respected (`MotionConfig reducedMotion="user"`).

**Check:** build + lint; frames of the landing page in headless Edge (light, dark, phone); reduced motion.

---

## Team feedback round (teammate's voice notes, 2026-12-06)

Source: four voice notes from the teammate, transcribed to Roman Urdu (`C:\Users\zunair\Desktop\Voice notes Roman Urdu.txt`, not in the repo) plus two screenshots (the "Your plan is ready" photo card, and the sidebar with a scrollbar at 100% zoom).

Decisions from the notes:
- **Focus on three modules: Resume Analyzer, Skill Gap Analyzer, Career Recommendation.** Make them strong, with more data, so the results look believable. Portfolio and Job market stay "Coming in the next phase". The Learning plan stays as it is (it works); later it may work like roadmap.sh (steps, resources, mark done / still learning).
- **Everything must look right at 100% browser zoom** on a normal laptop (the teammate only found it comfortable at 70 to 80%).
- Sample data stays honest: made-up companies, always labelled "sample". No real company names (would look like real adverts). Career names may follow roadmap.sh, but we write our own skill lists and resources (their roadmap content is their work).

### Phase F1: layout at 100% zoom (quick, visible)

- [x] Sidebar: the menu must not scroll at 100% on a 1366 × 768 laptop. Cause: the bottom block (Example data switch, guest note, two buttons, Account link) is tall, so the 8 links get a scroll box. Make the bottom block small (one-line guest note + one button) and move the Example data switch off the sidebar (it is a developer setting). No hamburger on laptops.
- [x] Resume result page: same content, less heavy. Score + 5 criteria in one compact card, "How to improve" shorter or folding open, less empty space.
- [x] Photo / graphic sections (My journey "Your plan is ready" card and two or three like it): replace big photos that say one sentence with something useful (e.g. the next learning step and progress), or make them much smaller.
- [x] "Upload a new resume" button: the teammate mentioned it (unclear what exactly). Asked 2026-12-06: user said leave it as it is.
- [x] Check every app page at 100% on 1366 × 768 and 1280 × 720, light and dark.

### Phase F2: Skill gaps as a job board (the main idea)

- [x] A list of sample job posts like a job site: title, made-up company, city, experience needed, short requirements, "Sample post" label. Search and filter by career and city.
- [x] Click a job → gap report against that job (reuses the paste-a-job-post report): what you have, partly have, what's missing, and a short summary in plain words ("You have 6 of 9 required skills; the main gaps are Power BI and statistics").
- [x] Keep "Paste a job post" and "Choose a career" as other options.
- [x] Backend: GET job posts (paged, filters) and a gap report by job post id.

### Phase F3: data (more and better, so results look believable)

- [x] **Job posts that read like real adverts**: rewrite the sample post generator so each post has a believable title, experience range ("1 to 3 years"), responsibilities, required and nice-to-have skills, city / remote, posted date. Still synthetic, made-up companies, labelled sample.
- [x] **More careers, a better list than roadmap.sh** (now 10; the teammate pointed at roadmap.sh's role list, checked 2026-12-06: about 30 roles). Their list is global, mixes senior jobs with first jobs, shows the same full roadmap to everyone, and has no local market or "how close are you". Ours, target 28 careers:
  - **Entry-level jobs a student can actually get**, with real first-job titles in Pakistan ("Associate Software Engineer", "Junior Data Analyst", "SQA Engineer"). Senior roles (Software Architect, Engineering Manager, Staff/Principal) are not recommended; they appear as "where this career leads" on each career.
  - **Proposed list (28):** keep the 10 (rename Frontend Architect → Frontend Developer; Full-Stack AI stays) and add: Full Stack Developer, AI Engineer (LLM apps, agents), MLOps Engineer, BI Analyst, Cloud Engineer (AWS / Azure, apart from DevOps), DevSecOps Engineer, Network Engineer, IT Support / System Administrator, Database Administrator, QA / SQA Engineer (test automation), Android Developer, iOS Developer, Game Developer, UI/UX Designer, Product Manager, Technical Writer, Blockchain Developer, and two that matter locally but roadmap.sh lacks: **WordPress / Shopify Developer** (big freelance market) and **Embedded / IoT Engineer** (CS / EE graduates).
  - **Each career has more than a skill list:** a plain description of the job, first-job titles, required / preferred / bonus skills, typical time to job-ready, related careers (easy switches), where it leads (senior roles), demand from sample posts, learning resources (links checked), sample job posts (for F2).
  - **Personal, not one roadmap for all:** the user sees "you're 62% there" and only the steps they're missing, in prerequisite order (our Learning plan already does this; roadmap.sh can't, it doesn't know your resume).
  - New skills the dictionary will need: Unity, Unreal Engine, Solidity, WordPress, Shopify, Postman, JMeter, Selenium-style automation (exists), CCNA-level networking (exists as Computer Networking), Embedded C / microcontrollers, Arduino / Raspberry Pi, product discovery / roadmapping, SEO basics, Active Directory / Windows Server, LLM agents.
  - We write our own skill lists and resources; career names only from roadmap.sh (their roadmap content is their work). Team reviews in REVIEW.md. Each new role needs 60+ sample job posts so job demand works.
- [x] **Resume data stored properly**: check that every analysis saves skills, education, experience and projects correctly in the database (re-analysis replaces, user edits kept), with a test per item; fix what's wrong.
- [x] Teammate's "scraped list of fields" = roadmap.sh's role list (checked 2026-12-06); the ask is a better list than theirs, see "More careers" above.

**F3 work order (2026-12-06; one step at a time, each checked before the next):**
- [x] **F3a: resume data stored properly.** Probe: strong.pdf → weak.pdf → strong.docx → strong.pdf on the live server; re-analysis replaces education / experience / projects with no duplicates, the score history is kept (newest shown), files and text deleted. Already correct; `tests/test_resume_storage.py` (7 tests) now guards every item: full fields, "Present" = no end date, replacement, history, confirmed / edited skills kept, profile delete removes everything, a guest who signs up keeps it. Skills page: dates shown safely when one is missing (`dateRange`, `joinParts`), degree without a field, bullet lines kept. Found for F4: the profile's "education background" stays empty although the resume lists a degree.
- [x] **F3b: more careers (10 → 29).** The 10 + the 19 in the list above (the list has 19, so 29, not 28). Renames keep the ids: `role_frontend_architect` → "Frontend Developer", `role_cloud_devops` → "DevOps Engineer" (Cloud Engineer is now its own career). New skills where a career needs them, and tools that were aliases of another skill become their own skills (Unity, Unreal Engine → were Game Development; Solidity, Smart Contracts → Blockchain; Arduino, Raspberry Pi, IoT, microcontrollers → Embedded Systems; Jetpack Compose → Android; SwiftUI → iOS; wireframing / prototyping → Figma). Every career gets: plain description, first-job titles, required / preferred / bonus skills (10 to 15), months to job-ready, related careers, where it leads (senior roles). Every skill a career lists gets 2 to 4 free resources, each URL requested automatically. New prerequisite links, no cycles. REVIEW.md section for the team. Backend: role fields stored and returned by `/roles` (DB rebuild). Frontend: role types + example data; the extra career facts shown on the Careers cards.
- [x] **F3c: job posts that read like real adverts**, for all 29 careers (60+ each): generator rewrite with an `experience` field ("1 to 3 years", "Fresh graduates welcome"), responsibilities, required / nice to have, city or remote, posted date; title rules for the new careers; `job_posting.experience` stored (replaces the F2 guess from the text); reload and re-check job demand per career.

### Phase F4: profile setup flow

- [x] After sign-up or Get started: upload the resume first, it fills the profile, then a "Complete your profile" step asks only for what's missing (student / graduate, education, experience level, interests, career goal).
- [x] Education, experience and projects become editable (add / edit / remove; SRDS FR-03/04 gap).

**F4 work order (2026-12-06):**
- [x] **F3 follow-up: job-post loading is slow again** (cause found: 16,020 phrases to embed but only 45 different; `MemoEmbeddings` in the loader embeds each once; timed run and loader tests still to check) (2,410 posts took 33 min, 965 took 3 min; SETUP_GUIDE says about 2 min). Find where the time goes and fix it; update the setup guide numbers.
- [x] **F4a backend:** add / edit / remove education, experience and projects (`/profiles/{id}/education`, `/experience`, `/projects`); an entry the user adds or edits becomes `source: user` and a new resume never deletes or duplicates it; the resume fills the profile's education background when it is empty (F3a finding); tests.
- [x] **F4b "Complete your profile":** after the first resume analysis, one card asks only for what is still missing (student / graduate, education background, experience level, interests, career goal), each pre-filled from the resume where we can; "Get started" for a new guest opens the Resume page first.
- [x] **F4c editing on the Skills page:** education, experience and projects get Add / Edit / Remove (small inline forms, plain errors).
- [ ] Check in the browser (laptop sizes, light / dark, phone). Not done yet: do it at the start of F5.

### Phase F5: Career Recommendation explained better

- [ ] Works with the larger career list (F3).
- [ ] Explanation also names the projects / experience that point to a career ("Your project 'Sales dashboard' points to Data Analyst").

**F5 work order (user, 2026-12-06: "use ESCO and continue F5, my teammate wants data, the card has to be realistic like a real job post card"):**
- [x] Explanation names the project or job that points to a career ("Your project "X" used A, B and C, which Y needs"; at least 2 shared skills). 2 tests pass.
- [ ] **ESCO data (PAUSED by the user, 2026-12-06: "forget the ESCO part for now")**: done so far: `scripts/fetch_esco.py` (29 careers → 27 ESCO occupations, "same" or "closest", saved in `data/esco/esco_careers.json`), `scripts/compare_esco.py` (only 45 of 501 ESCO skill titles map to our skills; optional lists name almost every language, so no automatic additions), `/roles` returns `esco` per career (`app/services/esco.py`, test). Not shown in the app yet. Original item: (European Commission skills and occupations database, free to reuse with a credit line): a script fetches the matching ESCO occupation(s) for each of the 29 careers with their essential and optional skills, saves them under `data/esco/` with the licence note; a report shows which ESCO skills our careers are missing; the team reviews additions in REVIEW.md; the app shows the ESCO description / skills with "Source: ESCO". roadmap.sh stays names only (their content is not ours to copy).
- [ ] **More data** for the teammate (paused with ESCO; the job posts gained salary, work setup and job type instead): whatever ESCO adds per career (description, alternative job titles, essential / optional skills) stored and shown; counts in the docs.
- [x] **Job post cards that look like a real job site**: company logo (initials), title, company, city, work setup (on-site / hybrid / remote), job type (full-time / internship), experience, posted "3 days ago", salary range in PKR (made up, labelled sample), skill tags, "You have N of M skills". Needs `work_setup`, `job_type`, `salary` fields in the sample posts.
- [x] Job-post loading slow: profiled; the spelling check re-prepared all 702 names for each of 21,218 words (609 of 670 s). `closest_spelling` now prepares names once and remembers answers: **33 min → 64 s**. With the embedding memo (`MemoEmbeddings`).
- [x] Careers page with 29 careers: top careers first with "Show all", field filter that doesn't wrap onto two rows.
- [ ] Check in the browser (F4 pages too), tests, docs.
- [x] Example data mode is now obvious: a strip on every app page with "Use my real data" (the teammate saw 8 job posts because example data was on).

### Phase F6: later in this round

**F6 work order (user, 2026-12-06: "on to F6 and admin dashboard"):**
- [x] **Admin dashboard, backend:** `is_admin` on accounts (added to the existing database automatically), `scripts/make_admin.py --email` (no way to make yourself admin from the app), `/api/admin/overview` (accounts, sign-ups per day, resumes analysed + average score, skill-gap reports by source, career runs, learning plans, most chosen careers, most common missing skills), `/api/admin/accounts` (paged list), data checks (careers below the job-post minimum, unmapped posts, failed resume uploads, old guest accounts, career skills without resources); non-admins get 404; tests.
- [x] **Admin dashboard, frontend:** `#admin` page, sidebar link only for admins: number tiles, sign-ups / resumes per day chart, top careers and missing skills, data checks (ok / needs a look), accounts table; example data for it; checked in the browser.
- [ ] Colour scheme rework: 2 or 3 options for the user to pick (people say the orange on grey looks Claude-made). Step 1 done: new logo **Summit** (user's pick of 4; the old 8-point star looked like Claude's logo). Step 2 done: the user's "Sensual" palette (burgundy #610C27 accent, blush, greige, off-white) applied app-wide; logo recoloured to match. Step 3 done: landing hero = app on a laptop + phone in 3D (straightens on scroll) with accent words in the headline, from the user's Dribbble reference video. Done since: Careers row fixed, hero pulled up, job board section, "Four steps" merged into "How it works". Then: numbers row, self-drawing icons, a cursor clicking Get started, new footer. Landing page list done; next: the user's next UI step.
- [ ] Accounts: sign up first or guest first? Decision for the user and the teammate.
- [ ] Cousin's notes on the animations (waiting for them).


- [ ] Colour scheme rework: people say it looks Claude-made (orange on grey / cream is close to Claude's own look). Own design pass with 2 or 3 options for the user to pick.
- [ ] Accounts: decide with the teammate whether people must sign up before using the app (now: guest first, "Sign up to save your progress" makes a real password account and keeps the data).
- [x] Admin dashboard (users, resumes analysed, data checks). Done in F6, see the work order above.
- [ ] Cousin's key points on the animations (waiting for them).

---

## Progress log

Add one line per finished phase: `YYYY-MM-DD — Phase N done — notes (Python version used, timings, anything changed from this plan)`.
- 2026-11-29 — Frontend reordered to the system flow ahead of Phase 6 (7-step journey, new nav order, chooseCareer, market_visited). Phases 0–5 not started.
- 2026-11-29 — Phase 0 done — Python **3.14.2** works (no 3.12 needed): spaCy 3.8.18, sentence-transformers 6.3.0, torch 2.15.0 (CPU), PyMuPDF 2.2, FastAPI 0.165.0; pinned in `requirements.txt`. `check_models.py`: cos(PostgreSQL, MySQL) = 0.547, cos(PostgreSQL, Painting) = 0.072. Load times on this machine: spaCy 15–32 s, embedding model 42 s cached (431 s first run incl. download) → load models **once at startup** and keep them out of per-test setup (session-scoped fixtures); consider `HF_HUB_OFFLINE=1` once cached. Note: MySQL/PostgreSQL similarity (0.55) is below `T_PARTIAL` 0.65 — check thresholds against real pairs in Phases 3–4. Git repo initialised at `E:\h.pr` (remote github.com/mzunair1200-byte/Skill_forge).
- 2026-11-29 — Phase 1 done — 22 tests pass (`pytest -q`, ~17 s); curl check OK (create → read back with same token 200, other token 404, delete 200). Additions beyond the plan: `app/ids.py` (`new_id`, `utcnow`), `app/schemas/common.py` (`UtcDatetime` → ISO with `Z`), `app/nlp/skill_normalizer.py` started early (`normalize_text`, `find_skill_exact`, `custom_skill_id`; Phase 3 extends it). `profile_skill` got `user_edited`, `removed_by_user` (soft delete so re-analysis won't bring removed skills back), `sort_order`. Skills not in the dictionary are returned with `skill_id = "custom_<name>"`. The browser's `ps_` id is kept when unused so later edits match. Missing/invalid token → 401; validation errors → 400 with a plain string `detail`. POST `/profiles` returns 201. **Port 8000 is used on this machine by another project** (`Desktop\mobile app\backend`), so the check ran on 8001 — sort out before Phase 6.
- 2026-11-29 — Phase 2 done — seed: **156 skills, 510 aliases, 105 prerequisite links, 5 roles (14–15 skills each, 74 role skills), 125 resources (145 resource-skill links)**; `seed_db.py` run twice gives identical counts. All 125 URLs requested automatically: 122 → 200, 3 → 403 (W3C, Harvard Stat 110, Tableau block scripts; flagged in REVIEW.md); 1 dead link (Storybook design-systems tutorial) replaced, 9 redirected URLs updated to their new address. Every skill a role needs (56, incl. prerequisites) has 2–4 resources. 33 tests pass (~93 s; embedding model loaded once per session). Server with models: ready in **46 s**, `/api/roles` returns 5 roles. Additions beyond the plan: `case_sensitive` flag on skills (Go, C, R, Swift — Phase 3 extractor must match these case-sensitively); validation logic in `app/seed.py` (script is a thin wrapper); `EmbeddingService` in `nlp/embedding_service.py`; startup loading in `main.load_models` behind `LOAD_MODELS` (tests set false); `SkillDictionary.terms()` for the Phase 3 PhraseMatcher, `most_similar()`, `prerequisites`. Close tools are aliases of one skill (vite→Webpack, cypress→Playwright, keras→TensorFlow, github→Git, grafana→Prometheus…) — listed in REVIEW.md for the team to confirm. Dev DB `skillforge.db` was deleted and re-seeded (new column; no migrations yet).
- 2026-11-29 — Phase 3 done — 67 tests pass (~106 s). Live check on port 8001: strong.pdf upload 201 → analysis 200 in **0.64 s** (NFR-P03 < 30 s), score 100, **26 skills**, upload folder empty afterwards; scanned.pdf → 422 with plain message. Server ready with models in ~52 s. Changes vs plan: (1) unknown terms are compared with dictionary **names and aliases** (not "name: description"): "Postgres DB" 0.89 vs 0.62, so T_SKILL_MATCH 0.80 / T_FLAG_MIN 0.55 work; `SkillDictionary.term_embeddings` + `best_term_match`. (2) A flagged term is stored as the **suggested** dictionary skill (skill_name = suggestion, original_name = resume text, confirmed false, reason 'Your resume says "X". We think this might be Y.') so 'Keep' on the Skills page means 'yes, that's right'. (3) Extra candidates come from splitting the Skills section on commas/bullets/pipes (not spaCy noun chunks); chunks that contain an exact hit, generic labels (Programming, Data, AI…) and filler (basics, familiar with…) are skipped. spaCy is loaded tokenizer-only. (4) Case-sensitive names (Go, C, R, Swift) only count in the Skills section. (5) Removed 15 everyday-word aliases that caused false matches (spring, cv, rest, dash, render, sketch, charts, monitoring, documentation, tf, dl, spark, hive, chef, puppet) → 495 aliases. (6) Text before the first heading is also scanned (resumes with no headings). (7) `extracted_skills` in the analysis response is the profile's **full** skill list after merging, because the frontend replaces its list with it. (8) Merge: user skill → source both; skills removed or renamed by the user are not re-added; earlier resume skills are kept. (9) Only one unanalysed upload per profile; GET analysis works while models load; resume routes answer 503 until models are ready. (10) New `entries.py` parses education/experience/projects. Sample resumes: strong.pdf (2 pages, repeated footer), weak.pdf, strong.docx (table + list bullets), scanned.pdf, not_really.pdf; the oversized and password-protected files are generated in tests. **Frontend follow-up for Phase 6:** after analysis the frontend doesn't reload education/experience/projects (ProfileContext only loads them at start) — reload the profile after analysis.
- 2026-11-29 — Phase 4 done — 80 tests pass (~160 s). Live check on port 8001 with the strong sample resume: Full-Stack AI 56.7% (8 matched, 1 partial: CI/CD <- GitHub Actions 0.70, 6 missing), ML Engineer 60% (PyTorch <- Deep Learning 0.67, Kubernetes <- Docker 0.58), Cloud DevOps 42.9%; each report ~0.35 s (NFR-P04 < 10 s). **T_PARTIAL changed 0.65 -> 0.55** after measuring 36 skill pairs on the "name: description" vectors: unrelated pairs max 0.49 (FastAPI/Python), close pairs 0.58-0.80; at 0.65 most close pairs (PyTorch/TensorFlow 0.62, Kubernetes/Docker 0.58) were 'missing'. SRDS p.81 leaves thresholds to implementation/evaluation, so this is a config value to re-check in ER evaluation. Notes: matched items get priority 'low' and score 0 (the type needs a priority; SRDS says only gaps are prioritised); ties sorted by role importance then name; `importance` returns the role level (required/preferred/bonus — the frontend type lacks 'bonus' but doesn't display it; widen the TS type in Phase 6); null fields (posting_frequency, matched_with_skill, category) are left out of the JSON because the frontend tests `posting_frequency !== undefined`. `classify()` is a pure function (tested without DB). Unknown role -> 404 'Career not found…'; routes answer 503 while models load.
- 2026-11-29 — Phase 5 done — 95 tests pass (~194 s). Live check on port 8001 with the strong sample resume: ML Engineer 8 steps / 44 weeks (Computer Networking added as 'Needed before AWS'), Cloud DevOps 9 steps / 19 weeks, **0 prerequisite-order violations**, ~0.6 s per plan (NFR-P06 < 15 s), 2-3 resources per step scoring 0.73-0.94. RELEVANCE_THRESHOLD 0.65 kept after measuring all 56 needed skills: resources written for the skill median 0.83 (p10 0.72), others median 0.35 (p90 0.54); the few others above 0.65 are genuinely related (GitLab CI/CD page for GitHub Actions, SQLBolt for PostgreSQL) and only fill a 3rd slot. Decisions: (1) cycle breaking drops the dependency ON the lowest-priority skill in the cycle, so that skill stops holding the others back and comes later; dropped links are logged. (2) The latest gap report for (profile, role) is reused only if it is newer than the user's last skill change, otherwise a fresh report is created. (3) Added prerequisites inherit the highest priority of the skills that need them; ties sorted by name. (4) Resource embeddings are computed once at startup (`load_resources` + `RelevanceScorer`); restart the server after re-seeding. (5) reason texts: 'Missing for <role>, <p> priority.', 'Partly there for <role>: you know <X>, which is close. <P> priority.', 'Needed before <skill>.' **To tune during evaluation:** week estimates add the hours of every kept resource (ML Engineer 44 weeks), which is generous; consider counting only the top resource.
- 2026-11-29 — Phase 6 done — **Backend port 8001** (user's choice; 8000 is another project). `.env`: VITE_API_BASE_URL=http://localhost:8001/api, VITE_USE_MOCK=false, VITE_LIVE_MODULES=profile,resume,gaps,learning; `isModuleLive`/`ModuleId` in client.ts; all 17 API functions switch per module; `ExampleDataNote` on Careers/Portfolio/Job market. Phase 3-4 follow-ups fixed: `reloadProfileDetails()` after resume analysis, `importance` type includes 'bonus'. Checks: `npm run build` OK, `npm run lint` exit 0; built bundle contains localhost:8001 and the module list; CORS preflight from http://localhost:5173 OK (allow-origin + X-Session-Token/Authorization); the frontend's request sequence replayed against the live backend: create profile -> getProfile -> roles -> analysis 404 -> upload 201 -> analyse 200 (1.1 s, score 100, 26 skills) -> profile reload (2 education, 2 experience, 2 projects) -> PUT skills -> PUT profile -> skill gap 200 (66.7%, user-added LLMs counted) -> learning path 200 (ML Engineer, 8 steps) -> delete 200; no null fields in gap items. **Not verified by Claude:** the visual walk-through in a browser (Claude in Chrome not installed) — user to confirm; an old `skillforge_use_mock=true` in localStorage keeps everything on example data until the header switch is turned off.
- 2026-11-29 — Phase 7 done — full backend README, root README.md, SkillForge AI/HANDOFF.md, SETUP_GUIDE.pdf (5-page teammate setup + test guide, built by scripts/make_setup_guide.py), dev CORS accepts any localhost port. Fresh clone checked for completeness (all files present, no .env/.venv/db/node_modules). The full reinstall from the clone could NOT run: C: drive full (0.06 GB free). Redo it on E: next session (not C:).
- 2026-11-29 — **Fresh install verified from the shared ZIP** (`E:\SkillForge_AI.zip`, commit b8c6c43) in a separate folder on E:, following SETUP_GUIDE.pdf: venv OK, pip install OK (17 min; first attempt hung silently on a dropped download — rerun with `--timeout 60 --retries 10` worked), check_models 0.547/0.072 OK, seed counts as in the guide, **97 tests passed**, frontend npm install + build + lint OK. Test copy deleted afterwards. Note for teammates: on a slow connection step 3.2 can take much longer than 10-20 min.
- 2026-12-01 — **Phase A1 done (backend accounts)** — `user_account` + `auth_session` tables, `profile.account_id` (one profile per account) replaces the anonymous session-token hash; scrypt passwords (`app/passwords.py`), `auth_service` (plain-language validation, register, login with 5-per-15-min limit → 429, sessions 30 days with remember-me else 24 h, logout, delete account), `/auth` routes (register 201, login, logout, me, DELETE account); `get_owned_profile` now checks the logged-in account, so every module route is protected. Tests use two pre-made test accounts. **113 tests pass** (28 auth/profile in 50 s; the other 85 in 15 min — slower than usual on this run). Dev `skillforge.db` deleted and re-seeded (counts unchanged). README API table + code map and HANDOFF updated. Next: Phase A2 (frontend login).
- 2026-12-01 — **Phase A2 done (frontend login)** — Log in / Sign up pages (`AuthLayout` with photo panel, show-password button, "Keep me logged in" = localStorage 30 days, else sessionStorage), login gate (every page except landing/login/signup shows Log in and returns to the page afterwards), header Log in / Sign up or account menu (name, email, Your skills and account, Log out), landing buttons go to Sign up / Log in when logged out, "Upload your resume to see …" on Skill gaps, Careers, Learning plan, Portfolio before a resume or skills exist (My journey skips its requests), Profile page "Your account" card with Delete my data + Delete my account. A 401 from the server ends the login in the app (event `skillforge:auth-expired`) and Log in shows "Your login has ended". A different account on the same browser starts with fresh journey progress. Example-data mode keeps a pretend login (any password). Checks: `tsc` + `npm run lint` + `npm run build` OK; frontend request sequence replayed against the live backend on 8001 (register 201 → me → profile/roles 200 → analysis 404 → wrong password 401 → duplicate 409 → logout → me 401 → login → delete account 200; CORS preflight OK). **Not verified by Claude:** the visual walk-through in a browser (no browser tool) — user to check.
- 2026-12-01 — **UI refresh planned** (user): Phase U1 quick fixes (favicon, page title, small "Upload a new resume" button, orange-600 accent), U2 sidebar layout + separate landing page + guest-first accounts (user chose guest accounts over removing login), U3 landing page rebuild like CVPilot (hero illustration from Canva). Phases A1/A2 not committed yet.
- 2026-12-01 — **Phase U1 done (quick fixes)** — favicon = white SkillForge star on an orange rounded square (`public/favicon.svg` + `favicon-32.png` + `apple-touch-icon.png`, theme-color meta); titles use "|" (`index.html` + per-page `PAGE_TITLES` in App.tsx, e.g. "Skill gaps | SkillForge"); Resume page: after an analysis the big upload box is replaced by a small "Upload a new resume" button in the page header (chosen file shows as a compact row with Analyse resume; same checks); accent tokens `--sf-accent*` (light: fills #ea580c, buttons #c2410c because white on #ea580c is only 3.6:1; dark: #fb923c with dark text) used for primary buttons, progress bars, journey bars, score ring, active nav underline, example-data switch, logo, account avatar, drop zone, chosen-career card border, sliders and chart series 1; "partly there" bar fill softened to `--sf-warning-fill` (#fcd34d). Filter chips, badges and dark cards stay zinc. Build + lint OK. **Not verified by Claude:** how it looks in the browser (no browser tool) — user to check light + dark.
- 2026-12-01 — **Phase U2 done (sidebar + guest first)** — Backend: `user_account.is_guest`, `email` nullable; POST `/auth/guest` (201; name "Guest", password "!" never verifies) and POST `/auth/upgrade` (guest → member: same account/profile/results, old guest sessions deleted, new token; 400 not a guest, 409 email taken); 7 new tests; dev DB deleted + re-seeded again. Frontend: `AppShell` is now a fixed left sidebar on lg (logo, nav with icons + accent bar on the active item, Example data + Dark theme switches, account area: guest = "Sign up to save your progress" + "I already have an account"; member = name/email → Skills page + Log out), top bar + slide-in menu (dialog, Escape, backdrop) below lg; new `PublicShell` (top bar: logo, theme, Log in, Get started/Open SkillForge) for landing, login, signup; login wall removed: any app page without a login calls `startAsGuest()` (deduplicated) unless a member's login has just ended (then Log in) or the server is unreachable (error + Try again); landing "Get started" → dashboard; Sign up upgrades a guest ("Save your progress"); Log in warns a guest that their guest work is left behind; Profile account card adapts for guests; `AccountMenu` removed; `useTheme` hook + `Switch` component. Checks: auth/profile tests 35 pass; `tsc`, lint, build OK; guest → save goal → upgrade → old token 401 → goal kept → login replayed against the live backend. Limitation (HANDOFF): old guest accounts are never cleaned up. **Not verified by Claude:** the browser walk-through — user to check.
- 2026-12-01 — **Phase U3 done (landing page rebuild)** except the Canva hero image — sections: hero (pill "Free career guidance for students", headline, Get started → app as guest, See how it works → scrolls, three ticks; right: `HeroPreview` = example resume score + skill match + learning plan, labelled "Example"), "Why you need SkillForge" (4 problem → answer cards, no invented statistics), "Four steps to a clear plan", "How it works" (4 alternating rows: resume check, skill gaps, learning plan, careers/job market, each with an HTML preview from `Components/Landing/Previews.tsx` and "Try it"), FAQ (7 questions, native `<details>` accordion), photo call-to-action (ridges), disclaimer. Previews follow the theme and are `role="img"` with text labels. Full backend suite after U2: **120 passed** (4 min 17 s). Build + lint OK. **Not verified by Claude:** the look in a browser — user to check.
- 2026-12-01 — Hero illustration generated in Canva (second attempt; the first, using the user's landing-page wording as the prompt, came out as a whole page mock-up). `LandingPage` now loads `public/hero-illustration.png` with `HeroPreview` as fallback; full-size file still to be downloaded by the user.
- 2026-12-02 — **Phase U3 finished** — hero illustration saved to `public/hero-illustration.webp` (Canva export, 1600×1205, WebP 23 KB) and shown on the landing page; build + lint OK. **Not verified by Claude:** the look in a browser (light + dark) — user to check.
- 2026-12-02 — Test run after U3: backend 120 passed; live API flow (guest → resume → skills → gaps + learning path for all 5 roles → sign-up → login → delete) OK; frontend modules compile, tsc OK. Issues found: `localhost` adds up to ~2 s per request (IPv6 tried first; backend IPv4 only) — to fix. User feedback: hero pill "Free career guidance for students" looked AI-made → removed; theme to be reworked later (user: the most important part).
- 2026-12-02 — Team fix board reviewed (most items done; open list + LLM decision in "Review of the team's fix board").
- 2026-12-02 — **Internal evaluation round planned** (team document + user scope): phases E0–E7 (open fixes, resume negation + real-stage agent animation, sample job-post data for the skill gap, paste-a-job-description + visual gap report, Career Recommendation backend with 10 roles, Careers frontend + 'Coming in the next phase' for Portfolio/Job market, app-wide motion, edge-case testing + demo script). Not started.
- 2026-12-06 — **Phase F1 done (layout at 100% zoom)** — Sidebar bottom block is now one account row (Guest / name, log-out icon) + one Sign up button; the Example data switch moved to a "For developers" card on the Account page (sidebar shows a small "Example data is on" tag when it is on; the profile-load error offers "Use example data"). Resume score card is one compact card: ring + five checks on the left (descriptions behind "What the checks mean"), top 3 tips on the right sorted by importance + "Show N more tips"; with no tips the right side lists what was checked. Career-goal card is one row on wide screens. My journey: the photo next-step card is a compact card with an orange edge; the "Your plan is ready" photo card became "Up next in your learning plan" (first three skills, weeks, first resource). Resume first visit: no photo tile, "What you'll get" sits inside the upload card. Page titles 2.75rem → 2.25rem, theme button floats top right instead of taking a row. `screenshot_app.py --fold` (viewport-only shots at 1366 × 657 and 1280 × 610 = laptop minus browser bars, with a sidebar-scroll / sideways-overflow check) and `--resume weak.pdf|none`: 0 problems on all 8 app pages, light and dark; finished-journey state checked too. "Upload a new resume" left as it is (user).
- 2026-12-02 — **Phase E0 done (open fixes)** — API URL is now `http://127.0.0.1:8001/api` (frontend `.env`, `.env.example`, `client.ts` default, frontend + backend README, SETUP_GUIDE.pdf rebuilt; frontend README also still said port 8000). Measured with fresh connections (curl): localhost 0.21 s per request (first PowerShell call 3.0 s), 127.0.0.1 0.007-0.010 s; CORS preflight from http://localhost:5173 to 127.0.0.1 OK (already allowed by `CORS_ORIGIN_REGEX`). Long dashes removed from visible text: My journey stats show "Not yet" (smaller, muted), SkillGapTable priority for matched skills "Not needed", Skills page dates "2022 to 2024" / "to present", mock data (project title, "2 or 3", "Q1 2025 to Q1 2026"); backend dashes are only parsing regexes (kept); seed JSON has none. Build + lint OK. **Open:** "swap positions" on the landing page waits for the user to name the two sections. **Not verified by Claude:** the look in a browser.
- 2026-12-02 — **Phase E1 done (Resume Analyzer: honest extraction + agents view)** — Negation / intent: `is_negated(text, pos)` in `skill_extractor.py` checks the same sentence before a mention (cut at contrast words: but, however, although, while…; last 8 words) for "no (prior) experience/knowledge", "not familiar", "unfamiliar", "never used", "don't know", "currently learning", "planning / want / would like / eager / hoping to learn", "interested in learning", or a sentence starting "Learning:" (anchored, so "Machine Learning: TensorFlow" still counts); negated hits are also kept out of the Skills-section leftovers. POST `/resume/analysis` now returns `stages` (read, sections, extract, match, score, save) with real ms and details. Live check: strong.pdf "2 pages, 336 words / 6 sections / 30 possible skills / 26 skills matched / Score 100 / 2 education entries, 2 jobs, 2 projects"; the first analysis after start-up spends ~2.7 s in matching (embedding warm-up), later ones < 0.1 s. Frontend: `Resume/AnalysisAgents` (6 named agents in a vertical timeline; only the first shows "Working…" while the request runs; then real stages play back 450 ms each, Skip, "Example numbers" badge in example-data mode; `motion-safe:` only, so reduced motion shows the steps without movement); `LoadingSpinner` lost its fake progress bar. Animation: CSS/Tailwind only (no `motion` library). Tests: 21 extractor unit tests + 2 API tests, **143 passed** (5 min). Build + lint OK. **Not verified by Claude:** the look in a browser (light, dark, phone).
- 2026-12-02 — **Phase E2 done (sample job-post data for the skill gap)** — `data/jobs/sample_job_posts.json`: 974 synthetic posts from `scripts/make_sample_job_posts.py` (fixed seed; 10 role families × 92 incl. the 5 E4 roles, 35 other titles, 19 re-posts; skill chances with trends; titles that name a skill always ask for it; at least 3 skills per role post). Tables `data_source`, `job_posting`, `role_market_stat`, `skill_market_stat`; `scripts/load_job_posts.py` (same extractor + normalizer as resumes; lines under Requirements/Nice to have… count as the skills section). Dev DB load: 955 stored, 19 duplicates removed, 460 mapped (92 per current role), 460 waiting for E4 roles, 35 unmapped, 9 posts without skills, 8.1 skills per post, 135 s. Extracted frequencies match the generator's chances (e.g. Full-Stack AI: LLMs 0.91, Python 0.83; MCP 2% → 25% over the year). Skill gap: `market_data_used` when the role has ≥ 30 posts; priorities change (Cloud DevOps AWS 0.887, Ansible falling 20 points); insights for gap skills + up to 5 FR-28 observations; `market_data` source info; all notes say "sample job posts". Frontend: sample wording in table + panel, "Also common in these posts", `sampleMarket` disclaimer. **5th new role = Data Engineer** (instead of UI/UX-minded Frontend Developer). Tests: 20 new, **163 passed** (5 min 45 s). Build + lint OK.
- 2026-12-02 — **Phase E3 done (paste a job post + visual skill gap report)** — POST `/skill-gap` takes `{role_id}` or `{job_description, job_title?}` (20 to 8000 characters; both/neither → 400 with a plain message; validator messages now shown as written). `split_job_post` groups lines into required/preferred (heading or the line itself: nice to have, preferred, bonus, a plus…) × skills/other section; skills found with the resume extractor; < 3 known skills → 400. Report table: `role_id` nullable, `source`, `job_title` (dev DB rebuilt, old file kept as `skillforge.db.bak-before-e3`). Live: a Junior Data Analyst post in 0.17 s (Statistics from "Basic statistics", Tableau partly there via Power BI, A/B testing preferred). Frontend: career / job-post toggle, textarea with count, why line per skill, source line under the match card, `GapCategoryChart` (skills by area), count-up % and growing bars (`utils/motion.ts`, reduced-motion safe). **Visual check by Claude** with the new `scripts/screenshot_app.py` (headless Edge, light/dark/phone): found and fixed the chart's overlapping axis title + reversed legend, a long why line, and **nice-to-have gaps shown as High priority** (score exactly 0.6) → "high" now needs > `PRIORITY_HIGH`. Tests: 7 new, **170 passed** (7 min), then the skill gap/job data/learning path tests again after the band change (55 passed). Build + lint OK.
- 2026-12-02 — **Phase E4 done (Career Recommendation Engine, backend)** — 5 roles added (Backend Engineer, Mobile App Developer, Data Analyst, Cybersecurity Analyst, Data Engineer; 12–14 skills each) → 10 roles, 137 role skills; 56 resources (all 200 after updating 12 moved/redirected URLs; 1 broken R4DS link fixed), 6 prerequisite links; REVIEW.md "Phase E4 additions". Profile `experience_level` + `preferred_industry`. `RecommendationService` (Algorithm 5.3: SM via the gap `classify`, partial = 0.5; SS cosine on a fixed 0.10–0.70 line; MD posts / max posts; IA interests + industry + goal; weights 0.40/0.30/0.20/0.10 rescaled; explanation from the numbers). POST `/profiles/{id}/recommendations`; tables `recommendation_run`, `career_recommendation`. Live (strong.pdf): Full-Stack AI 84.0, ML Engineer 80.7, Backend 80.5 … Cybersecurity 46.7; 1.8 s first call, 0.45 s after. Sample data gives every role 92 posts, so MD adds the same 20 points to all. Dev DB rebuilt (`skillforge.db.bak-before-e4`), job posts reloaded: 920 mapped, 35 unmapped. Tests: 16 new; full run 185 passed + 1 outdated E2 test (expected the mobile role to be missing) updated → **186 pass**. Build + lint OK; My journey checked in headless Edge.
- 2026-12-03 — **Phase E5 done (Careers live + next-phase screens)** — `recommendations` added to `VITE_LIVE_MODULES`. Server: each recommendation also returns `contributions` (rescaled weight × score per factor, null when not used), `required_skills` (the role's required level), `post_count` and `sample_data` (from `role_market_stat`); computed when the response is built, so no DB change; 2 tests extended (16 pass). Careers page: cards show the explanation (without its "How the X% adds up" sentence, which the factor rows show), have / learn chips, and a "How the X% adds up" toggle (open on the first card) with 4 factor rows (+N points, "Not used" with the reason, "in 92 sample job posts"), the sample-data note and required skills; sliders recompute the points the same way as the server; "Left out for now" note with an Add your interests link. Skills page: experience level select + preferred industry (saving clears the old recommendations). Portfolio + Job market: `ComingSoonPage` (what it will do, no example numbers), "Soon" sidebar tag; journey counts 5 steps, 6–7 "Coming soon" with a dashed line; Learning plan footer → My journey; Skill gaps footer text now matches its Careers button. **Visual check by Claude** (headless Edge, light/dark/phone): the first version was 7,200 px tall with every breakdown open and the explanation repeating the numbers → collapsed breakdowns + shorter explanation (4,900 px); "Not used" no longer shown twice. Live (strong.pdf + interests): Full-Stack AI 81%, ML Engineer 78%; interests +5.9 points; "As a student…" hint shown. Build + lint OK. **Not walked by Claude:** clicking through Choose this career → Learning plan in the browser (both pages checked separately).
- 2026-12-03 — After E5 (user review): account settings moved to their own Account page (Skills page = what the resume and the user tell us). Career goal now decides the target career: asked on the Resume page right after the analysis and chosen from the 10 careers on the Skills page (the old free-text goal only worked when it matched a career title exactly); Skill gaps and the Learning plan follow it; "Choose this career" updates it. Learning plan stays live (bonus module). Skill check on the sample resumes: every extracted skill traces to resume text (Vue → Vue.js, Agile → Agile and Scrum, data structures → DSA, Neural nets → Deep Learning, team player → Teamwork). **For Phase E7:** grouped aliases (Vite → Webpack, Keras → TensorFlow, Cypress → Playwright, GitHub → Git, Grafana → Prometheus) can add a skill name the resume doesn't use, and a new upload keeps the previous resume's skills.
- 2026-12-03 — **Phase E6 done (motion)** — reference: the user's video of saai.pro (cursor agents that draw selection boxes with size labels, text highlighted as if typed, sections revealed on scroll); adapted, not copied, to our light zinc + orange theme. CSS only: tokens (150 / 320 / 600 ms, one ease-out curve) in `index.css`, same numbers in `utils/motion.ts`. Page sections rise in (50 ms apart) on each page change; `AgentLoader` for the AI requests (Skill gaps, job post, Careers, Learning plan): three cursors named after the real steps move over a wireframe while boxes are drawn, no fake progress; resume agents draw a selection box around the active step; progress bars grow, journey bars fill in turn, My journey numbers count up (Skill gaps already did, E3), gap rows / skill chips / review items rise in one by one, buttons squeeze on press, recommendation cards lift on hover. Longest movement 600 ms (bars), loops only in the loader. Reduced motion: still loader picture, final numbers, full bars. **Checked by Claude** in headless Edge: loader frames taken while the real API request was held with DevTools Fetch (cursors and boxes move between frames; size labels were clipped by the drawing mask → moved inside), finished pages after release (nothing left invisible), and `--reduced` screenshots. Build + lint OK. **Not checked:** how smooth it feels on a real phone (user to try).
- 2026-12-03 — **Phase E7 done (edge-case testing + hand-off)** — 13 made-up edge-case resumes (`scripts/make_edge_resumes.py` → `tests/fixtures/edge_resumes/`, expected results in `expected.json` written before the first run): two columns, skills table (docx), unusual headings, no headings, very short, six pages, image only, misspellings, negations, everyday words (go, R&D, swift, spring, rest), non-technical, English + Urdu (docx), formerly grouped tools. **First run 11/13**, two real failures: (1) "Javascipt" suggested as Java → spelling check `SkillDictionary.closest_spelling` (one typo, two for 9+ letters, 6+ letter words, never case-sensitive names; 5-letter everyday words like reach/flash matched React/Flask, so the minimum is 6) flags "Did you mean JavaScript?"; (2) Vite/Keras/Cypress/Grafana shown as Webpack/TensorFlow/Playwright/Prometheus → 15 tools became their own skills and 15 different-tool aliases were dropped (171 skills, 477 aliases; skill gap now says "partly there": Webpack ← Vite 0.68). Also: a new resume replaces the previous resume's skills (user-added/renamed stay). **After: 13/13** in pytest (`tests/test_edge_resumes.py`) and live (`scripts/check_edge_resumes.py`, table in HANDOFF §6). Dev DB re-seeded + job posts reloaded (920 mapped, unchanged). Full backend suite **210 passed** (7 min). Frontend build + lint OK. Whole-flow walk-through in headless Edge (guest → strong.pdf → goal Data Scientist → Skills → Skill gaps → Careers → Learning plan → My journey): found and fixed a Phase E6 bug, the Skills page chips had lost their pill layout (a PowerShell replacement dropped the class); E6's visual check had not covered that page. `DEMO.md` written (setup, page by page, job post to paste, honest answers on the sample job data and where the AI is). HANDOFF §5 limits + §6 results, REVIEW.md "Phase E7", READMEs, SETUP_GUIDE.pdf counts. `screenshot_app.py` now waits for Edge's DevTools port (it failed once on a busy machine).
- 2026-12-03 — **Round check after E7** — all E0–E7 tasks verified (only E0 "swap positions" still waits for the user): 210 backend tests pass (8.5 min), frontend build + lint OK, edge-case resumes 13/13 against the live server, live flow OK (6 real stages, sample job data used and labelled, pasted job post incl. vague-post 400, 10 careers whose points add up to the score, learning plan). One fix: every career had 92 sample posts, so job demand added the same 20 points to all; `POSTS_PER_ROLE` now 65 to 125 (invented, documented), 984 posts, reloaded (965 stored, 930 mapped); demand now changes the order (e.g. Backend Engineer up); DEMO numbers re-checked live (Full-Stack AI first at ~84%).
- 2026-12-04 — **Phase M1 done (page build animation)** — `BuildStage` in AppShell: every on-screen section shows as a dashed wireframe at once, a named cursor (Layout / Content / Polish, taking turns) drags a blue selection box over it (corner handles, real W × H), the section fades in 150 ms into the drag, the box holds and lets go (1.3 s); sections 210 ms apart, max 8 boxes, the rest just fade in; results that replace a loader are built when they appear (MutationObserver). Page titles typed in with a caret, then shown selected (no layout shift; screen readers get the title at once). Bar "Building this page · N of M" → "Page built · Replay" (3.5 s). Sidebar switch "Build animation" (`skillforge_build_motion`); off or reduced motion → E6 rise / nothing. Also fixed: pages opened from a "next step" button now start at the top. Checked in headless Edge with screencast frames (light 1366, dark 390): first version left the page blank until the first box and name tags pushed past the right edge (horizontal scrollbar) → wireframes shown at once, tags flip left near the edge, overlay clipped. Frame rate in headless Edge with it on vs off: same within noise (this machine is busy; long frames also happen with it off, from dev mode). Removed a blur on appearing sections (costly without a GPU). Build + lint OK. **Not checked by Claude:** the feel in the user's real browser.
- 2026-12-04 — **Phase M2 done (all four requests)** — (1) "Build animation" switch removed; `useBuildMotion` now only checks reduced motion. (2) Dark theme: new `ThemeButton` (sun/moon, same as the landing page) at the top right of app pages on large screens and in the phone top bar; the sidebar keeps only "Example data". (3) `motion` 15.0.0 installed (Framer Motion's current package; npm cache on E:). (4) Landing page: headline words rise in one by one, then paragraph, buttons and ticks; the hero picture comes in and floats gently; section headings and cards reveal on scroll one after another (cards lift on hover); how-it-works text and previews slide in from opposite sides; FAQ rows come in, open answers rise; the closing photo zooms out; arrow on Get started nudges on hover. `MotionConfig reducedMotion="user"` → fades only. Checked in headless Edge: after scrolling the whole page no element is left hidden; measured in the page on a phone width: first word 0.93 opacity while the last is 0.00 at 585 ms, all in by ~1.1 s; app shows one theme button and no theme/animation switches. Build (main chunk 525 KB) + lint OK. **Not checked by Claude:** the feel in the user's browser.
- 2026-12-04 — Landing hero picture replaced (user: the Canva illustration looked generic): new `HeroRouteMap` (contour map, resume with skills marked, dotted trail past the skills to learn up to the career). Build + lint OK; checked in the browser on desktop and phone, light and dark.
- 2026-12-04 — Resume-reading limits from HANDOFF §5 fixed (user request): short typos, skills implied by what the person did (suggestions only, never a tool), Urdu skill names and headings, sturdier headings + skill lists without a heading. 266 backend tests pass, 13/13 edge resumes live. Team to do: Urdu spellings and phrase rules in REVIEW.md.
- 2026-12-06 — Team feedback round planned from the teammate's voice notes (F1 layout at 100% zoom, F2 job board for skill gaps, F3 data, F4 profile setup, F5 career explanations, F6 colours / accounts / admin). Not started.
- 2026-12-06 — **Phase F2 done (Skill gaps as a job board)** — Backend: `GET /profiles/{id}/job-posts` (`services/market/job_board.py`; search over title, company, city, career and skill names; career + city filters; sort `match` = biggest share of skills you have, or `newest`; pages; per post `skills` with `have`, `have_count` / `skill_count`; `experience` read from the title and text because the sample posts have no experience field yet (F3 adds one): 290 Entry level, 290 Not stated, 69 Internship, the rest "N+ years" / Senior; posts with fewer than 3 known skills left off (931 of 965 listed); database only, so it works while the models load; 80 to 170 ms). `POST /skill-gap {job_post_id}` → report with `source: "job_post"` and `job_post` (full text); 404 unknown post, 400 too few skills; career reports are not replaced. 17 new tests. Frontend: Skill gaps opens on **Job posts** (tabs Job posts / A career / Paste a job post); `JobBoard` (search with a short pause, career, city, sort, cards with "Sample post", company · city · experience · date, "You have N of M skills" bar, skill chips with the missing ones first, Show more); a post opens its report with a header (Back to job posts keeps the filters), a plain sentence (`gapSummaryText`: "You have 4 of 5 required skills. The main gap is Statistics.", also on career and pasted reports) and the full post beside the table; example-data mode has 8 made-up posts. Checked in headless Edge (light, dark, phone, search, open, back, example data). Cold first load in the dev server takes 5 to 8 s before the first API call (the app's code loading), not the board.
- 2026-12-06 — **Phase F3a done (resume data)** — storage was already right (probe over 4 analyses); 7 new tests guard it; Skills page date / degree / bullet display fixed. Found for F4: profile "education background" not filled from the resume.
- 2026-12-06 — **Phase F3b done (29 careers)** — 19 new careers + 2 renames (ids kept) + Frontend Developer made entry-level; 60 new skills (231), 702 aliases, 163 prerequisite links, 359 resources (178 new, every URL requested: 29 moved pages updated, 10 replaced (404 / generic page / Oracle Live SQL gone), 7 that refuse scripts listed in REVIEW.md). Career facts on every career, returned by `/roles`, shown on Careers cards. Recommendation check with 29 careers found the prose description deciding rankings by noise (Network Engineer over Cybersecurity Analyst for a pen-testing profile; Full Stack over Frontend for a frontend-only one): the similarity factor now uses title + skills (measured 12/14 → 14/14 on 7 old + 7 new clear profiles; 7 new cases added to the test). Dev DB rebuilt. Job demand still only for the original 10 careers (F3c). Field filter chips now 14 (two rows): F5.
- 2026-12-06 — **Phase F3c done (job posts that read like adverts)** — generator rewritten for 29 careers: 2,410 posts (60 to 130 per career, invented, all different), company line, about the role, duties, requirements with an experience line and a degree line, nice to have, work setup (on-site / hybrid / remote), benefits, how to apply; `experience` field per post matching its level (10% internships, 35% junior / associate, 35% mid, 20% senior); fresh-graduate and intern posts never ask for "N+ years"; soft skills worded like adverts; only English spellings (the Urdu aliases were leaking in); acronyms kept upper-case. Title rules for 29 careers, specific before broad, checked for every title at every level. `job_posting.experience` stored (job board shows it; the F2 text guess only for older data). Tests: dataset covers 29 careers with 60+ each, experience on every role post, no Urdu, 24 more title cases; job tests 63 passed. Dev DB rebuilt again for the new column. Docs with the final load numbers follow in the F4 commit.
- 2026-12-06 — **Phase F4 code done (profile setup)** — Backend: add / edit / remove routes for education, experience, projects (`app/api/entries.py`, `app/services/entry_service.py`, `EducationIn` / `ExperienceIn` / `ProjectIn`); added or edited entries become `source: user`, a new resume never deletes or duplicates them (matched by school + degree, job + company, project name); the resume fills an empty education background ("BS Computer Science, Northfield University"); 10 tests pass. Frontend: `CompleteProfileCard` on the Resume page asks only what is missing (career goal, student / graduate, education, interests) and replaces the career-goal card; Skills page `EntrySections` with Add / Edit / Remove; "Get started" opens the Resume page for a new visitor; the profile is re-read after an analysis. Type-check + lint clean. Loader speed-up added (see F3 follow-up). **Still to check:** browser walk-through, timed load, full test run.
- 2026-12-06 — **Phase F5 done (ESCO paused)** — Careers: explanation names the user's project or job with 2+ of the career's skills; top 6 careers + target career, "Show all 29 careers", a Field drop-down instead of 14 chips. Job board cards like a job site: company logo tile (initials, soft colour), title, company · city, posted "2 months ago", tags for work setup / job type / experience / salary (PKR, invented, 70% of posts; interns get a stipend), skill tags (have = green), footer with the match bar, Sample post and View job; the job report header matches. Sample posts: "Title Intern", `work_setup`, `job_type`, `salary_min` / `salary_max` fields (stored; `init_db` now adds new nullable columns to an existing database, so no rebuild). Loader 33 min → 64 s (spelling-check cache + embedding memo). Example-data strip on every page. ESCO data fetched and served by `/roles` but paused (user). Dev DB reloaded (2,363 posts, 1,601 with salary, 205 internships).
- 2026-12-06 — **F6 admin dashboard done** — `is_admin` on accounts (added to existing databases at startup), `scripts/make_admin.py --email / --remove / --list` (the only way to make an admin; guests can't be admins), `/api/admin/overview` + `/api/admin/accounts` (404 for non-admins), `app/services/admin_service.py` (accounts, sign-ups and resumes per day for 30 days, average score and bands, reports by source, top career goals, most missing skills, data counts, 6 data checks), 5 tests. Frontend `#admin` (`AdminPage`): number tiles, 30-day chart, two ranked lists, data checks, searchable accounts table with pages; sidebar **Admin** link only for admins; example numbers in example-data mode. Checked in headless Edge with a temporary admin (deleted after): light, dark, phone, no layout problems.
