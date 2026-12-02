# CLAUDE.md — SkillForge AI (project map)

> **RULE FOR CLAUDE: Read this file first instead of re-scanning the folder.**
> **After EVERY change to the project (new file, deleted file, renamed file, new feature, bug fix, new API call, new state, new dependency, config change), update the matching section(s) of this file AND add a line to the [Change log](#change-log) at the bottom, in the same turn.**
> Keep it accurate: if something here is wrong or outdated, fix it.

Last full analysis: 2026-11-25 (updated after the guided-journey redesign)

---

## 1. What this is

**SkillForge AI** — a career-intelligence web app (COMSATS Final Year Project). Users upload a resume, get an ATS score, see skill gaps for a target role, get career recommendations, a learning path, portfolio advice and job-market analytics.

- Frontend: React 19 + TypeScript + Vite 8 (complete, runs on example data).
- The **backend (FastAPI)** lives in `SkillForge AI/skillforge-backend/` following `SkillForge AI/plan.md`, one phase per session (**all Phases 0–7 done** 2026-11-29: Resume Analyzer, Skill Gap Analyzer and Learning Path Generator work and the frontend uses them; team checklist in `SkillForge AI/HANDOFF.md`). See [§16 Backend](#16-backend-skillforge-backend). The frontend expects it at **`http://127.0.0.1:8001/api`** (not `localhost`: on this Windows machine `localhost` tries IPv6 first and adds 0.2 to 3 s per request) (port 8001 chosen by the user because 8000 is used by another project).
- The app has a **Mock mode** (built-in sample data, no backend needed) and a **Live mode** (calls backend).
- **Accounts (2026-12-01):** **guest first.** "Get started" opens the app and quietly creates a guest account (no email/password); "Sign up to save your progress" upgrades it to a full account and keeps all data; returning users log in with email + password. Each account owns one profile. Example-data mode keeps a pretend login (any password works).
- **Git repo** rooted at `E:\h.pr` (branch `main`, remote `origin` = https://github.com/mzunair1200-byte/Skill_forge). Commits are authored as **Muhammad Zunair** (repo-local `git config`), with **no Claude co-author line**. Root `.gitignore` excludes PDFs (proposal/SRDS), `.env` (use `.env.example`), `node_modules`, `dist`, `.venv`, `*.db`, uploads, `.claude/settings.local.json`.
- Code comments/UI text reference spec documents: **SRDS** tables (5.5–5.18), **FR-xx** (functional requirements), **UC-xx** (use cases), **NFR-xx**, Algorithms 5.2–5.6. Keep these references when editing.

## 2. Folder layout

```
E:\h.pr\
├── CLAUDE.md                         ← this file
├── README.md                         ← GitHub front page: what the project is, folders, quick start, module status
├── .gitignore                        ← repo-wide ignore rules
├── Proposal Form (1).pdf, SkillForge_AI_SRDS_Revised (2).pdf  ← project docs (not committed)
└── SkillForge AI\
    ├── CHANGES.md                    ← list of bug fixes/cleanup already done (history doc)
    ├── HANDOFF.md                    ← team checklist: seed review, settings to tune, ER-08/ER-09, limitations
    ├── plan.md                       ← phase-by-phase build guide for the FastAPI backend (Resume Analyzer, Skill Gap, Learning Path); Phases 0–5 done
    ├── skillforge-backend\           ← FastAPI backend (in progress) — details in §16
    │   ├── .venv\                    ← Python 3.14.2 venv (not committed)
    │   ├── app\                      ← main.py, config.py, db.py, ids.py, errors.py, security.py, seed.py, models\, schemas\, api\, nlp\, services\
    │   ├── data\seed\                ← skills.json, roles.json, prerequisites.json, resources.json, REVIEW.md (team checklist)
    │   ├── data\jobs\                ← sample_job_posts.json (974 SYNTHETIC posts, Phase E2), role_title_rules.json, README.md
    │   ├── tests\                    ← pytest (conftest + test_api_profiles/skills/roles/resume, test_seed, test_resume_units); fixtures\resumes\ = 5 fictional sample resumes
    │   ├── scripts\check_models.py   ← Phase 0 check: loads spaCy + all-MiniLM-L6-v2, prints similarities
    │   ├── scripts\seed_db.py        ← create tables + load seed files (idempotent), prints counts
    │   ├── scripts\load_job_posts.py ← load a job-post file (default the sample one), build market statistics, print data-quality summary; `--remap` re-maps titles to roles
    │   ├── scripts\make_sample_job_posts.py ← regenerates data\jobs\sample_job_posts.json (fixed seed)
    │   ├── scripts\screenshot_app.py ← **visual check**: headless Microsoft Edge (DevTools protocol, `websockets`) logs in as a fresh guest with strong.pdf and saves PNGs of pages in light, dark and phone width (`--out E:\sf_shots --pages gaps,dashboard`); needs backend + frontend running; guest deleted afterwards
    │   ├── scripts\make_sample_resumes.py ← regenerates tests\fixtures\resumes\ (strong.pdf, weak.pdf, strong.docx, scanned.pdf, not_really.pdf)
    │   ├── storage\uploads\          ← temp resume files (contents not committed)
    │   ├── requirements.txt          ← pinned deps (FastAPI, SQLAlchemy, spaCy, sentence-transformers, torch CPU, PyMuPDF, python-docx…)
    │   ├── .env.example              ← optional settings
    │   └── README.md                 ← setup, run, test, API table
    └── skillforge-frontend\
        ├── .env                      ← VITE_API_BASE_URL (8001), VITE_USE_MOCK=false, VITE_LIVE_MODULES, VITE_APP_NAME, VITE_APP_VERSION (not committed; .env.example is)
        ├── .gitignore, .oxlintrc.json
        ├── index.html                ← loads Google Fonts (Plus Jakarta Sans, JetBrains Mono), mounts /src/main.tsx
        ├── package.json / package-lock.json
        ├── tsconfig.json / tsconfig.app.json / tsconfig.node.json
        ├── vite.config.ts            ← port 5173, host:true, chunkSizeWarningLimit 5000 (Plotly)
        ├── README.md                 ← setup + backend API docs
        ├── public\                ← favicon.svg (white star on orange rounded square), favicon-32.png, apple-touch-icon.png, hero-illustration.webp (landing hero, from Canva)
        ├── dist\                     ← BUILD OUTPUT (generated by `npm run build`, don't edit)
        └── src\
            ├── main.tsx              ← entry; applies saved dark theme before render; StrictMode
            ├── App.tsx               ← hash router (switch on PageId) wrapped in ProfileProvider; AppShell (sidebar) for app pages, PublicShell for landing/login/signup
            ├── index.css             ← Tailwind entry: zinc theme tokens (--sf-*), @theme mapping, dark variant
            ├── API_Client\
            │   ├── client.ts         ← axios instance, session token, profile id storage, mock switch, ApiError
            │   ├── skillforgeApi.ts  ← every API function (mock branch + live branch)
            │   ├── types.ts          ← all TypeScript interfaces (match SRDS Tables 5.5–5.9)
            │   └── mockData.ts       ← all MOCK_* sample data (~790 lines)
            ├── context\
            │   └── ProfileContext.tsx← global state + actions (useProfile hook)
            ├── Pages\                ← one component per screen (11 pages incl. LoginPage, SignupPage)
            ├── Components\           ← UI (UI primitives, Auth, Journey, Common, Gaps, Layout, LearningPath, Portfolio, Recommendations, Resume)
            ├── Charts\PlotlyChart.tsx← lazy-loaded Plotly wrapper (theme-aware)
            ├── types\plotly.d.ts     ← minimal type decl for plotly.js-dist-min
            └── utils\
                ├── ui.ts             ← cx(), buttonClass(), inputClass, ButtonVariant/ButtonSize
                ├── labels.ts         ← plain-language labels: SKILL_CATEGORIES, GAP_STATUS, PRIORITY, SKILL_SOURCE, pct()
                ├── motion.ts         ← MOTION durations, prefersReducedMotion(), useCountUp(target), useMounted() (Phase E3; E6 extends)
                ├── photos.ts         ← PHOTOS (Unsplash CDN URLs + alt text): forestFog, forestPath, crossroads, studying, ridges
                ├── theme.ts          ← useTheme() (isDark, toggleTheme; saves skillforge_theme, fires THEME_CHANGE_EVENT)
                ├── auth.ts           ← sign-up/login form checks matching the server: checkName, checkEmail, checkNewPassword, PASSWORD_HINT
                ├── journey.ts        ← JOURNEY_STEPS (7 steps, system-flow order), TOTAL_STEPS, completedSteps(), nextStep(), stepForPage(), stepLabel()
                └── chartTheme.ts     ← THEME_CHANGE_EVENT, themeColor(), chartSeriesColors(), useChartColors()
```

## 3. Commands

Run inside `SkillForge AI\skillforge-frontend`:

| Command | What it does |
|---|---|
| `npm install` | install deps |
| `npm run dev` | dev server → http://localhost:5173 |
| `npm run build` | `tsc -b && vite build` → `dist/` (type-check fails on unused locals/params) |
| `npm run preview` | serve the build |
| `npm run lint` | oxlint (react, typescript, oxc plugins) |

Requires Node **20.19+ or 22.12+**.

Backend (run inside `SkillForge AI\skillforge-backend`, PowerShell):

| Command | What it does |
|---|---|
| `.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8001` | API → http://127.0.0.1:8001/api, docs at `/docs` (startup ~50 s) |
| `.\.venv\Scripts\python.exe scripts\seed_db.py` | load `data/seed/*.json` into `skillforge.db` (run once after setup; again after editing seed files) |
| `.\.venv\Scripts\python.exe scripts\load_job_posts.py` | load the sample job posts + build market statistics (~2 min; after seed_db; again after a DB rebuild) |
| `.\.venv\Scripts\python.exe -m pytest -q` | tests (temp DB + upload dir; ~2 min because the embedding model loads once) |
| `.\.venv\Scripts\python.exe scripts\make_sample_resumes.py` | regenerate the fictional test resumes |
| `.\.venv\Scripts\python.exe scripts\check_models.py` | NLP model check |

SkillForge's backend uses **port 8001** (decided 2026-11-29): port 8000 on this machine is taken by another project (`C:\Users\zunair\Desktop\mobile app\backend`, uvicorn) — don't kill it. To run the whole app: start the backend (above), then `npm run dev` in the frontend.

## 4. Tech stack / dependencies

- **react / react-dom** ^19.3.1
- **axios** ^1.21.1 — HTTP client
- **lucide-react** ^1.80.0 — icons
- **plotly.js-dist-min** ^2.35.2 — charts (bundled, lazy-loaded, works offline)
- Dev: typescript ~7.0.2, vite ^8.3.6, @vitejs/plugin-react ^6.1.2, oxlint ^1.90.0, @types/*, **tailwindcss ^4.3.5 + @tailwindcss/vite ^4.3.5** (plugin in `vite.config.ts`; no tailwind.config file: v4 CSS-first config in `index.css`)
- **No router library** — navigation is via `window.location.hash`.
- Font: **Inter** (Google Fonts link in `index.html`).
- **No frontend tests** exist (backend has pytest, see §16).
- **Animation: CSS / Tailwind only** (Phase E1 decision, no `motion` library): transitions + keyframes in `index.css` (`sf-fade-in`), always through `motion-safe:` / `motion-reduce:` classes so `prefers-reduced-motion` turns movement off.

TS settings of note (`tsconfig.app.json`): target ES2023, `noUnusedLocals`, `noUnusedParameters`, `noFallthroughCasesInSwitch`, `jsx: react-jsx`, `moduleResolution: bundler`.

## 5. Configuration & browser storage

`.env` keys: `VITE_API_BASE_URL` (default `http://127.0.0.1:8001/api`), `VITE_USE_MOCK` (`true` = every module on example data), `VITE_LIVE_MODULES` (comma list of live modules: profile, resume, gaps, learning, recommendations, portfolio, market; empty = all live; currently `profile,resume,gaps,learning`), `VITE_APP_NAME`, `VITE_APP_VERSION`.

localStorage keys:

| Key | Set in | Meaning |
|---|---|---|
| `skillforge_auth_token_mock` / `_live` | client.ts | login token (`sf_auth_…` from the server; `sf_mock_…` pretend login). **localStorage** when "Keep me logged in" is ticked, else **sessionStorage**. Sent as `Authorization: Bearer` |
| `skillforge_last_account_mock` / `_live` | client.ts | account that last logged in here; a different account clears journey progress (`rememberAccount`) |
| `skillforge_mock_account` | skillforgeApi.ts | pretend account `{account_id, name, email, is_guest}` in example-data mode |
| `skillforge_session_token`, `skillforge_active_profile_id[_mock/_live]` | client.ts | **legacy** keys from before accounts; removed on login/logout |
| `skillforge_use_mock` | client.ts | `'true'/'false'` overrides `VITE_USE_MOCK` |
| `skillforge_theme` | AppShell / main.tsx | `'dark'` or `'light'`; dark sets `data-theme="dark"` on `<html>` |
| `skillforge_target_role_mock` / `_live` | client.ts | career currently shown/targeted (`getSavedTargetRole`/`saveTargetRole`); cleared by `clearLocalProgress()` |
| `skillforge_flag_career_chosen_<mode>`, `skillforge_flag_market_visited_<mode>` | client.ts | journey flags (`getJourneyFlag`/`setJourneyFlag`); all `skillforge_flag_*` keys cleared by `clearLocalProgress()` (log out, delete data/account, different account) |

Mock mode logic (`isMockMode`): localStorage override → else `VITE_USE_MOCK==='true'` or no `VITE_API_BASE_URL`. Per-module: `isModuleLive(m)` = not mock mode AND (`VITE_LIVE_MODULES` unset or lists `m`). **Note:** an old `skillforge_use_mock=true` in localStorage overrides `.env` — turn off the header "Example data" switch to use the server.

## 6. API layer

### client.ts
- `apiClient` axios instance, baseURL from env, **timeout 45 s**, JSON headers.
- Request interceptor adds `Authorization: Bearer <login token>` when logged in. Response interceptor: a **401** on anything except `/auth/login` and `/auth/register` while a token exists → `clearAuthToken()` + `window` event `AUTH_EXPIRED_EVENT` (`skillforge:auth-expired`); then converts errors to `ApiError(message, status)`; message = FastAPI `detail` → `message` → `Request failed (status)` → "Could not reach the SkillForge server…".
- Exports: `ApiError`, `AUTH_EXPIRED_EVENT`, `getAuthToken`, `saveAuthToken(token, rememberMe)`, `clearAuthToken`, `rememberAccount(id)` (true if a different account than last time), `getSavedTargetRole`, `saveTargetRole`, `getJourneyFlag`, `setJourneyFlag` (type `JourneyFlag`), `clearLocalProgress`, `isMockMode`, `setMockMode`, `isModuleLive` (type `ModuleId`), `isUnbuiltModule` (not mock mode and module not live), `apiClient` (default). Accounts belong to module `profile`.

### skillforgeApi.ts — every function has `if (!isModuleLive('<module>')) { await delay(ms); return MOCK... }` then a live call. Modules: profile/skills/roles → `profile`; upload/analyze/getResumeAnalysis → `resume`; createSkillGapReport → `gaps`; getLearningPath → `learning`; getCareerRecommendations → `recommendations`; getPortfolioGuidance → `portfolio`; market functions → `market`. **Live mode never falls back to mock data.**

| Function | Live endpoint | Mock delay |
|---|---|---|
| `createGuest()` → `AuthResult` | POST `/auth/guest` `{remember_me: true}` | 200 |
| `upgradeAccount(name, email, password, rememberMe)` → `AuthResult` | POST `/auth/upgrade` (guest → member, same profile) | 400 |
| `register(name, email, password, rememberMe)` → `AuthResult` | POST `/auth/register` | 400 (pretend: saves `skillforge_mock_account`) |
| `login(email, password, rememberMe)` → `AuthResult` | POST `/auth/login` | 400 (pretend: any password) |
| `logout()` | POST `/auth/logout` | 150 |
| `getMe()` → `MeResult {account, profile_id}` | GET `/auth/me` (mock: 401 if no pretend account) | 150 |
| `deleteAccount()` | DELETE `/auth/account` | 200 |
| `createProfile(data?)` (not used by the app any more; sign-up creates the profile) | POST `/profiles` | 300 |
| `getProfile(id)` → `{profile, education, experience, projects, skills}` | GET `/profiles/{id}` | 250 |
| `updateProfile(id, data)` | PUT `/profiles/{id}` | 200 |
| `deleteProfile(id)` | DELETE `/profiles/{id}` | 200 |
| `uploadResume(id, file)` | POST `/profiles/{id}/resume` (multipart `file`) | 1200 |
| `analyzeResume(id)` → `AnalysisResult {ats_result, extracted_skills, stages}` | POST `/profiles/{id}/resume/analysis` | 900 (mock stages `MOCK_ANALYSIS_STAGES`) |
| `getResumeAnalysis(id)` → `AtsResult` (404 = none yet) | GET `/profiles/{id}/resume/analysis` | 200 |
| `getProfileSkills(id)` | GET `/profiles/{id}/skills` | 150 |
| `updateProfileSkills(id, skills)` | PUT `/profiles/{id}/skills` body `{skills}` | 300 |
| `getRoles()` | GET `/roles` | 150 |
| `createSkillGapReport(id, roleId)` | POST `/profiles/{id}/skill-gap` body `{role_id}` | 1000 |
| `createJobPostSkillGapReport(id, text, title?)` | POST `/profiles/{id}/skill-gap` body `{job_description, job_title}` (Phase E3) | 1000 (mock: the mock report with `source: 'job_description'`, no market data) |
| `getCareerRecommendations(id)` | POST `/profiles/{id}/recommendations` | 1200 |
| `getLearningPath(id, roleId)` | POST `/profiles/{id}/learning-path` body `{role_id}` | 1400 |
| `getPortfolioGuidance(id, goal?)` | POST `/profiles/{id}/portfolio-guidance` body `{career_goal}` | 1300 |
| `getMarketOverview(category?)` | GET `/market/overview?category=` | 200 |
| `getMarketTrends(roleId?)` | GET `/market/trends?role_id=` (mock filters by role; `'all'` = everything) | 250 |
| `getMarketLocations()` | GET `/market/locations` | 200 |

### types.ts (main interfaces)
`Account`, `AuthResult`, `MeResult`, `Profile` (`account_id`), `ProfileEducation`, `ProfileExperience`, `ProfileProject`, `Resume`, `AtsCriteriaScores` (5 criteria: section_availability, contact_information, structure_formatting, readability, skills_experience), `AtsSuggestion`, `AtsResult`, `AnalysisStageKey`, `AnalysisStage` (key, label, ms, detail), `AnalysisResult`, `Skill`, `SkillAlias`, `SkillPrerequisite`, `ProfileSkill` (source resume/user/both, confidence 0–1, confirmed_by_user, flagged_reason), `CareerRole`, `RoleSkill`, `SkillGapStatus` (matched|partial|missing), `SkillPriority`, `SkillGapItem`, `MarketInsight` (+ `in_role_profile?`: false = FR-28 observation), `MarketDataInfo` (role_post_count, sample_data, period), `SkillGapReport` (summary + items + market_insights + `market_data?`; `role_id?` missing for a pasted job post, `source?` role|job_description, `job_title?`), `WeightsUsed`, `RecommendationRun`, `CareerRecommendation` (final/skill_match/semantic/demand/interest scores), `LearningResource`, `LearningStep`, `LearningPath`, `ProjectPresentation`, `PortfolioGuidance`, `VisualMockupData`, `MarketAggregate`, `MarketOverviewData`, `MarketTrendPoint`, `MarketLocationData`.

### mockData.ts exports
`MOCK_PROFILE` (id `prof_demo_01`, goal "Full-Stack AI Application Engineer"), `MOCK_EDUCATION`, `MOCK_EXPERIENCE`, `MOCK_PROJECTS`, `MOCK_SKILLS` (9 skills), `MOCK_ATS_RESULT`, `MOCK_ANALYSIS_STAGES` (6 example stages whose numbers agree with the other mocks), `MOCK_CAREER_ROLES`, `MOCK_SKILL_GAP_REPORT`, `MOCK_RECOMMENDATION_RUN`, `MOCK_RECOMMENDATIONS` (4), `MOCK_LEARNING_PATH`, `MOCK_PORTFOLIO_GUIDANCE`, `MOCK_MARKET_OVERVIEW`, `MOCK_MARKET_TRENDS`, `MOCK_LOCATION_DATA`.

Role ids: `role_fullstack_ai`, `role_ml_engineer`, `role_cloud_devops`, `role_data_scientist`, `role_frontend_architect`.

## 7. Global state — `context/ProfileContext.tsx`

`ProfileProvider` wraps the app; use `useProfile()` anywhere.

**State:** `account` (logged-in `Account` (guest or member) or null), `isGuest`, `authReady` (saved login checked), `authNotice` (e.g. "Your login has ended. Please log in again."), `hasSkillData` (derived: `atsResult` or any skills), `profile`, `education`, `experience`, `projects`, `skills`, `atsResult`, `roles`, `selectedRoleId` (starts from saved target role), `selectedRole` (derived), `roleChosen` (true once the user chose a career on the Careers page; flag `career_chosen`), `marketVisited` (Job market page opened; flag `market_visited`), `skillGapReport`, `recommendations`, `learningPath`, `portfolioGuidance`, `loading`, `error`, `mockMode`.

**Actions:** `startAsGuest()` (creates a guest + loads its profile; one request even if called twice; errors go to `error`), `login(email, password, rememberMe)` / `signup(name, email, password, rememberMe)` (signup **upgrades** the current guest, else registers; throw `ApiError` for the form; save token, `startAccount`, load profile), `logout()` (server logout, clear token + local progress, reload on `#landing`), `deleteAccount()` (throws on failure; then like logout), `toggleMockMode(enabled)` (saves + reloads page), `setSelectedRoleId(id)` (switches the career shown, saves it, clears gap report + learning path; does NOT count as choosing), `chooseCareer(id)` (sets the career_chosen flag + setSelectedRoleId; used by Careers "Choose this career"), `markMarketVisited()`, `updateProfileInfo(updates)`, `addSkill(name, category='backend')` (rejects duplicates), `confirmSkill(id)`, `editSkill(id, name, category?)`, `discardSkill(id)`, `setAtsResult`, `setSkills` (no persist — used after resume analysis), `reloadProfileDetails()` (re-reads education/experience/projects; called after resume analysis), `loadSkillGap(roleId?)`, `loadRecommendations()`, `loadLearningPath(roleId?)`, `loadPortfolioGuidance(goal?)`, `resetAll()` ("Delete my data": deletes the profile on the server, clears local progress, reloads; the account stays and `/auth/me` creates a fresh empty profile).

**Key behaviours:**
- **Init on mount:** no saved login token → nothing to load (`authReady` true, logged out). Token → `getMe` (401 ⇒ forget token, logged out) → `startAccount` → `loadProfileData(profile_id)`: `getProfile` + `getRoles` → `getResumeAnalysis` (404 ignored) → set state. `AUTH_EXPIRED_EVENT` → `clearUserState()`; `authNotice` only if the account was a member (an expired guest just becomes a new guest). Initial role via `pickInitialRole`: current if valid → role whose title equals career_goal → `role_fullstack_ai` (`DEFAULT_ROLE_ID`) → first role.
- **`track(fn)`** counts in-flight requests (`pendingRef`) so `loading` only goes false when all finish.
- **Stale-response guards:** `gapRequestRef`, `pathRequestRef`, `recsRequestRef` — responses applied only if the counter hasn't moved.
- **Any skill change** (`commitSkills`) → invalidates gap report, learning path and recommendations; persists via `updateProfileSkills` when user-initiated.

## 8. Routing & layout

- `App.tsx`: browser tab title per page from `PAGE_TITLES` ("Skill gaps | SkillForge"). `PageId` from `location.hash`; invalid/empty hash → `landing`. **Shells:** `PUBLIC_PAGES` (landing, login, signup) use `PublicShell`; all other pages use `AppShell` (sidebar). **Guest first:** an app page with no login calls `startAsGuest()` (spinner "Getting things ready…"), except when a member's login has just ended (`authNotice` → `LoginPage` with `returnTo`) or loading failed (`error` → the shell's error + Try again). Opening login/signup while logged in as a **member** → dashboard (once, after `authReady`); guests may open both. `handleNavigate` sets state + hash; `hashchange` listener handles back/forward. Pages get `onNavigate` where they link onwards (dashboard, landing, resume, profile, recommendations, gaps, learning).
- **PageId values:** `landing`, `dashboard`, `profile`, `resume`, `gaps`, `recommendations`, `learning`, `portfolio`, `market`, `login`, `signup` (defined in `Components/Layout/AppShell.tsx`).
- **To add a page:** create `Pages/XPage.tsx` → add id to `PageId` union (AppShell) → add to `NAV_ITEMS` (AppShell) → add to `validPages` and the `switch` in `App.tsx`.

`AppShell.tsx` (**left sidebar**, Phase U2): fixed `w-64` sidebar on lg (`bg-soft`, border-r): LogoMark + "SkillForge" → landing; nav `NAV_ITEMS` with lucide icons in system-flow order (My journey, Resume, Skills, Skill gaps, Careers, Learning plan, Portfolio, Job market; active = `bg-subtle` + orange bar on the left + orange icon; "Example" tag on unbuilt modules); `Switch`es Example data + Dark theme; account area (guest: note + "Sign up to save your progress" + "I already have an account"; member: initial/name/email → Skills page, Log out). Below lg: sticky top bar (logo + Menu button) opening the same sidebar as a slide-in dialog (Escape/backdrop close, focus moves in). Main column `lg:pl-64`, `max-w-6xl`, footer. `PublicShell.tsx`: top bar (logo, theme button, Log in unless member/on login page, "Get started" or "Open SkillForge" → dashboard), main, footer. Shows "We couldn't load your profile" ErrorAlert when loading fails. Theme toggle dispatches `THEME_CHANGE_EVENT` so charts redraw. (Old "Reset session" button replaced by "Delete my data" on the Profile page.)

**Guided journey (`utils/journey.ts`, `TOTAL_STEPS` = 7, system-flow order):** 1 Resume (`resume`, done when `atsResult`), 2 Skills (`profile`, done when skills exist and none unconfirmed), 3 Skill gaps (`gaps`, done when `skillGapReport`), 4 Career (`recommendations`, done when `roleChosen`), 5 Learning (`learning`, done when a learning path exists for the selected role), 6 Portfolio (`portfolio`, done when `portfolioGuidance`), 7 Job market (`market`, done when `marketVisited`). Each page's eyebrow comes from `stepLabel(page)` ("Step N of 7") and ends with a `StepFooter` to the next step (Resume→Skills→Skill gaps→Careers; "Choose this career"→Learning plan→Portfolio→Job market→My journey). `JourneySteps` grid: `sm:grid-cols-4 lg:grid-cols-7`.

## 9. Pages (`src/Pages`)

All UI text is plain language (no FR/UC/algorithm labels).

| Page | Hash | Contents |
|---|---|---|
| `LoginPage` | `login` (PublicShell; also shown in the app after a member's login ended) | `AuthLayout`: email, password (show/hide), "Keep me logged in", plain errors (wrong login, too many attempts), `authNotice`; for a guest a note that guest work is left behind (link: sign up instead); link to Sign up; goes to `returnTo` or dashboard |
| `SignupPage` | `signup` (PublicShell) | guest: "Save your progress" / "Save my progress" (upgrade, then dashboard); otherwise "Create your account" (then Resume). Name, email, password (hint: 8+ chars with a letter and a number), "Keep me logged in"; client checks from `utils/auth.ts`; 409 shows "Log in instead" |
| `LandingPage` | `landing` (PublicShell) | **Rebuilt in Phase U3 (CVPilot-style):** hero (headline "Find your way into the career you want." — the "Free career guidance for students" pill was removed 2026-12-02 because it looked AI-made, Get started → dashboard as guest ("Continue my journey" with a login), See how it works → scrolls to #how-heading, three ticks; right `HeroImage`: `public/hero-illustration.webp` (Canva media MAHcgcTsqnQ, 1600×1205, 23 KB), falling back to `HeroPreview` if it fails to load), "Why you need SkillForge" (4 problem → answer cards), "Four steps to a clear plan", "How it works" (4 alternating rows with previews + Try it), FAQ (7 `<details>`), photo CTA (ridges) + Log in for non-members, disclaimer. |
| `DashboardPage` ("My journey") | `dashboard` | "You're N of 7 steps in"; `JourneySteps` tracker with per-step notes; photo **Next step** card (forest path) with one white pill button; 4 stats as large numbers over a thin top rule (resume score, role match, top career fit, learning plan; small muted "Not yet" when missing); Skills to work on next (top 4 gaps); Best-fit careers (compact cards). Auto-loads gap report + recommendations |
| `ResumeAnalyzerPage` | `resume` | Step 1 of 7. First visit: photo tile "What you'll get" beside the upload box (2fr/3fr on lg). After an analysis: no box, just a small **Upload a new resume** button in the page header (chosen file → compact row with Analyse resume). Drag-and-drop / choose file; client checks PDF/DOCX, ≤5 MB, ≥50 bytes; "Try a sample resume" (example-data mode only); while analysing, `AnalysisAgents` (real stages played back, Skip); then `AtsScoreCard` + `SkillReviewList` + StepFooter → Skills |
| `ProfilePage` (nav "Skills") | `profile` | Step 2 of 7. `SkillReviewList`; About you form (career goal, education background, interest chips, save); Experience + Education (read-only, from resume); Projects (read-only); StepFooter → Skill gaps; **Your account** card (member: logged in as …; guest: note + "Sign up to save your progress" button): **Delete my data** (two-click confirm → `resetAll`, keeps the account) and **Delete my account** (two-click confirm → `deleteAccount`, logs out) |
| `RecommendationsPage` | `recommendations` | Step 4 of 7. "What matters to you" panel (4 sliders, re-orders on this page only; factors without data are skipped and weights rescaled); field filter chips; `RoleRecommendationCard` list ("Choose this career" → `chooseCareer`, goes to Learning plan; "See skill gaps" → switches role, goes to Skill gaps) |
| `SkillGapPage` | `gaps` | Step 3 of 7. Toggle **Choose a career / Paste a job post** (Phase E3). Career: select (switching doesn't count as choosing; first report uses the career-goal role). Job post: optional title + textarea with character count (20–8000), "Check my skills against this job"; the job report lives in page state only (not in context, so My journey and the learning plan stay on the career). Report view: `MatchCard` (count-up %, bar segments grow in, source line "Priorities also use N sample job posts…" or the pasted-job note), `SkillGapTable` (why line per skill) + `GapCategoryChart` beside `MarketInsightsPanel` (job post: a note instead); StepFooter → Careers only in career mode |
| `LearningPathPage` | `learning` | Step 5 of 7. Career select; stats (weeks, skills, foundations added, resources); timeline of `LearningStepCard`; StepFooter → portfolio |
| `PortfolioAdvisorPage` | `portfolio` | Step 6 of 7. Career goal input; Your introduction (hero + pitch + copy button + skills); Sections to include; Look and feel (palette swatches, fonts, layout); Projects to feature; `VisualMockupPreview`; StepFooter → Job market |
| `MarketAnalyticsPage` | `market` | Step 7 of 7 (opening it calls `markMarketVisited`). Calls the API directly (not context). Field filter (passes category to `getMarketOverview`); data notice (posts, period, sources, "Limited data" threshold from `minimum_threshold_applied`); charts: job posts by role, most requested skills, demand over time (role filter), compare two roles; location cards with "Limited data" badge; StepFooter → My journey |

Pages that auto-load data use a `useEffect` keyed on `profile?.profile_id` (+ `selectedRoleId`, `hasSkillData`) so opening them directly by URL works. **Before a resume or any skills exist** (`!hasSkillData`), Skill gaps, Careers, Learning plan and Portfolio show `NeedsResume` ("Upload your resume to see …", buttons Upload my resume / Add skills by hand) and make no requests; My journey skips its gap/recommendation requests; Job market stays open.

Removed in the redesign: Table 5.16 test-scenario buttons, skill-gap α/T_partial sliders, learning-path relevance/weight sliders + "simulate cycle" + graph view, "simulate market data missing", "simulate generator failure", the made-up "emerging skills" calculation, hard-coded ATS check lists/weights.

## 10. Components (`src/Components`)

| Component | Props | Purpose |
|---|---|---|
| `UI/Photo` | photo, width?, decorative?, eager? | full-bleed `<img>` with srcSet, lazy loading, muted colour (`saturate-[.55]`), zinc-800 fallback. Also exports `LogoMark` (thin 8-point star SVG used in the header and landing) |
| `UI/primitives` | — | `Button` (pill shape; variant primary/secondary/ghost/danger/inverse/onPhoto, size sm/md/lg), `Card`, `Badge` (tone neutral/danger/warning/success/solid/outline), `PageHeader` (eyebrow, title, description, actions), `SectionTitle`, `ProgressBar` (value, label), `SelectField` (label, hideLabel) |
| `Auth/AuthLayout` | title, description, photoCaption | Log in / Sign up frame (forestPath photo panel on lg + form column). Also exports `TextField` (label, error/hint with `aria-describedby`), `PasswordField` (show/hide button), `RememberMe` checkbox |
| `Layout/PublicShell` | activePage, onNavigate, children | top-bar layout for landing/login/signup |
| `Layout/Switch` | label, checked, onChange, title? | labelled on/off switch (`role="switch"`, accent when on) used in the sidebar |
| `Common/NeedsResume` | what, onNavigate | "Upload your resume to see {what}" with Upload my resume / Add skills by hand |
| `Landing/Previews` | — | static HTML previews for the landing page (`role="img"` + text label, example values, theme-aware): `HeroPreview` (score ring, skill match, skills, plan; "Example" tag), `ResumePreview`, `GapsPreview`, `PlanPreview`, `CareersPreview` |
| `Journey/JourneySteps` | done, current, onNavigate, notes? | 7-step tracker: a thin bar per step (filled = done, grey = up next), 01–07 number, title, note |
| `Journey/StepFooter` | text, actionLabel, target, onNavigate | "what's next" bar at the bottom of a page |
| `Common/EmptyState` | icon?, title, description, actionText?, onAction? | empty placeholder |
| `Common/ErrorAlert` | title?, message, onRetry? | error box with "Try again" |
| `Common/LoadingSpinner` | message? | spinner + message (the fake staged progress was removed in Phase E1) |
| `Resume/AnalysisAgents` | stages (null = request running), waitingText, example?, onDone | resume processing view: 6 "agents" (Reader, Organiser, Skill spotter, Matcher, Scorer, Recorder) in a vertical timeline. While the request runs only the first shows "Working…"; then the real `stages` play back 450 ms each with their real detail + ms, the connector line fills, 0.7 s pause → `onDone`. Skip button; "Example numbers" badge in example-data mode; `motion-safe:` only |
| `Common/ExampleDataNote` | module, compact?, className? | "**This is example data.** This part of SkillForge is currently being built, so what you see here is sample data, not your own results." (compact: "Example data. This part is currently being built.") — under the header of Careers, Portfolio, Job market and in My journey's Best-fit careers card when that module isn't built; hidden when the header switch is on. Uses `isUnbuiltModule(m)` (client.ts). The top nav also shows a small **Example** tag on Careers, Portfolio, Job market, and My journey labels the stat "Top career fit (example)" |
| `Layout/AppShell` | activePage, onNavigate, children | sidebar shell (slide-in menu on phones); exports `PageId` |
| `Layout/DisclaimerBanner` | type 'ats' / 'general' / 'market' / 'sampleMarket' | small "guidance, not guarantees" note |
| `Resume/AtsScoreCard` | result | score ring, label (Strong / Good / Needs work), 5 criteria bars with plain descriptions, suggestions by severity, ATS disclaimer |
| `Resume/SkillReviewList` | skills, onConfirm, onEdit, onDiscard, onAddSkill | "N skills need your review" (Keep / Edit / Remove), confirmed skill chips (edit/remove), add-skill form with duplicate check |
| `Gaps/SkillGapTable` | items, sampleData?, targetTitle?, fromJobPost? | under each skill a **why line** ("Required for Data Scientist · in 62% of sample job posts", "Nice to have in this job post"); filter chips (All / Missing / Partly there / You have it, `aria-pressed`), table sorted by status then priority_score; details column in plain words |
| `Gaps/GapCategoryChart` | items | Phase E3: Plotly stacked horizontal bars per skill category (have / partly / missing, same colours as the match bar, theme-aware), hover lists the skills, screen-reader text version |
| `Gaps/MarketInsightsPanel` | insights?, marketDataUsed?, marketData? | "What employers are asking for" (separate from role requirements; "From N sample job posts … (made for testing, not real adverts)"), then "Also common in these posts" for `in_role_profile: false` observations; `sampleMarket` disclaimer for sample data; or "not enough data" message |
| `Recommendations/RoleRecommendationCard` | recommendation, isTarget?, onSelectRole, onViewGaps, compact? | full card (fit %, explanation, 4 factor bars, have/learn skill chips; buttons "Choose this career" / "See my learning plan" when target, and "See skill gaps") or compact row for the journey page |
| `LearningPath/LearningStepCard` | step, isLast? | timeline item: skill, prerequisite note, weeks, reason, resources (link, type, source, hours, description, topic chips) or "no good resource" message |
| `Portfolio/VisualMockupPreview` | guidance | wireframe sketch in the suggested palette by layout_type, or "preview isn't available" |

Deleted: `Common/StatusBadge.tsx`, `utils/clickable.ts`.

`Charts/PlotlyChart` — props: data, layout?, config?, style?, chartId?. Lazy `import('plotly.js-dist-min')` once; font/grid colours from theme vars; redraws on `THEME_CHANGE_EVENT`; mode bar hidden. Pages get series colours from `useChartColors()`.

## 11. Styling (Tailwind v4, zinc + white)

- **Accent (Phase U1, 2026-12-01): orange.** Tokens `accent` (fills: bars, rings, journey, nav underline, switch, logo; #ea580c light / #fb923c dark), `accent-strong` + `accent-hover` + `accent-fg` (primary buttons: #c2410c with white text in light mode for contrast, #fb923c with dark text in dark mode), `accent-soft`, `accent-text` (small orange text), `warning-fill` (soft amber #fcd34d for the "partly there" bar). `--sf-chart-1` = accent. Use accent only for main actions, progress and highlights; filter chips, badges, dark cards and text stay zinc.
- `index.css`: `@import "tailwindcss"`; `@custom-variant dark` = `[data-theme=dark]`; raw tokens `--sf-*` on `:root` (light) and `[data-theme='dark']`; `@theme inline` maps them to Tailwind colours.
- **Semantic colour classes (use these, not raw zinc-*):** `accent*` (see above), `page`, `surface`, `soft` (zinc-50), `subtle` (zinc-100), `line` (zinc-200), `line-strong` (zinc-300), `fg` (zinc-900), `fg-muted` (zinc-600), `fg-subtle` (zinc-500), `primary` (zinc-900; white in dark), `primary-fg`, `primary-hover`, `inverse` / `inverse-fg` / `inverse-muted` (dark hero and next-step cards), `danger`/`danger-soft`, `warning`/`warning-soft`, `success`/`success-soft`. Chart series: `--sf-chart-1..5`.
- Red / amber / green only for status (missing / partly there / have). Orange accent for actions/progress/highlights. Everything else is zinc.
- **Design language (from the Dribbble reference the user gave, Nixtio landing page):** full-bleed muted nature photography in `rounded-3xl` frames with a dark overlay for text, large light-weight headlines (`font-normal`/`font-medium`, `tracking-tight`, up to `text-7xl`), pill buttons, mixed photo + text tiles, editorial numbered rows with thin dividers (01, 02, 03), arrow-up-right links. Cards `rounded-2xl`, inner items `rounded-xl`.
- **Avoid "AI template" look:** no pill badges with a coloured dot above headlines, no emoji, no icons in coloured squares, no uppercase letter-spaced eyebrows, no decorative gradients (dark gradients only over photos for legibility), no `font-bold` headings.
- Photos: Landing (closing CTA `ridges`; the hero uses the Canva illustration `hero-illustration.webp`), Log in/Sign up (`forestPath`), Journey next-step card (`forestPath`; `ridges` when all done), Resume page first visit only (`studying` tile "What you'll get" beside the upload box; hidden once a result exists). **Decision (user left it to Claude): no photo headers on tool pages** (Profile, Careers, Skill gaps, Learning plan, Portfolio, Job market) because they push data down and compete with charts/tables. They load from images.unsplash.com, so they need internet; bundling them into `public/` is an option if offline demos matter.
- Grids: always give a base `grid-cols-1` (a grid with only `lg:grid-cols-*` sizes to its content and overflows on phones).
- Accessibility: real `<button>`s for clickable cards, `aria-pressed` filter chips, labels on all inputs, skip link, focus ring from the `:focus-visible` base style.

## 12. Conventions & gotchas

- Imports use folder names with capitals: `API_Client`, `Pages`, `Components`, `Charts`; lower-case: `context`, `utils`, `types`.
- Components are `export const X: React.FC<Props>` **and** `export default X`. Non-component helpers go in `utils/` (oxlint `only-export-components`).
- Mock mode must stay working: any new API function needs both a mock branch and a live branch (add mock data to `mockData.ts`, types to `types.ts`).
- Never fall back to mock data in live mode; surface errors via context `error` / `ErrorAlert`.
- Unused variables/params break `npm run build`.
- Write UI copy in plain language; keep spec references (FR/UC/SRDS) in code comments only.
- **No long dashes (— or –) in visible text** (team fix board): use words ("2022 to 2024", "Not yet", a colon). Dashes in backend parsing regexes are fine.
- The dev-server console keeps stale HMR errors across edits; reload the page before trusting it.

## 13. Open items / not done

- **Backend plan complete (Phases 0–7 done 2026-11-29, see §16 and `SkillForge AI/HANDOFF.md`).** Next work: the remaining modules (Career Recommendation, AI Portfolio Advisor, Job Market) (faster startup was done 2026-11-29: server answers in ~8 s, AI ready ~1 min later). **Plan: `SkillForge AI/plan.md`** (phases 0–7 with checkboxes and Progress log): first three modules = Resume Analyzer, Skill Gap Analyzer, Personalized Learning Path Generator; SQLite for dev (PostgreSQL later); real models (spaCy, Sentence Transformers all-MiniLM-L6-v2, PyMuPDF, python-docx); backend folder will be `SkillForge AI/skillforge-backend/`. Decisions made (plan §0): try Python 3.14, fall back to 3.12 with user OK; per-module live switch `VITE_LIVE_MODULES`; Claude drafts seed data, team reviews; Claude generates fictional sample resumes; this backend is the shared base for later modules.
- **LLM (decided 2026-12-02):** add an LLM only for the Portfolio Advisor, a second check on unsure resume skills, and short explanations; keep the current pipeline as the base; every LLM feature needs a no-key fallback. Details + open fix list from the team board: `plan.md` "Review of the team's fix board".
- **Theme rework later (user, 2026-12-02):** the theme / look is the most important part of the project and needs more work after the current fixes. (The `localhost` delay was fixed in Phase E0: the frontend uses `127.0.0.1`.)
- **UI refresh next (user, 2026-12-01), before the remaining modules:** `plan.md` "UI refresh": U1 quick fixes (favicon, title, small re-upload button, **orange-600 `#EA580C` accent**), U2 left sidebar + separate landing page + **guest-first accounts** ("Get started" opens the dashboard with a background guest account; Sign up keeps the data), U3 CVPilot-style landing page (hero illustration made in Canva). **All three done 2026-12-02.**
- **Internal evaluation round (planned 2026-12-02, `plan.md` "Internal evaluation round", phases E0–E7):** team document's Phase 1 = Resume Analyzer, Skill Gap Analyzer, **Career Recommendation Engine** (to build; Learning Path stays live). This round: open fixes, resume negation + real-stage "AI agents" animation, **sample (synthetic) job-post data** feeding skill-gap priorities (always labelled as sample data; real dataset recommended before final evaluation; never leaked API keys), paste-a-job-description gap report, Career Recommendation (Alg. 5.3, roles 5 → 10, experience level + preferred industry), Portfolio + Job market → "Coming in the next phase", app-wide motion (reduced-motion safe), edge-case resume tests + DEMO.md. No LLM this round.
- **System flow (user, 2026-11-29): Resume → Skills → Skill Gaps → Career → Learning → Portfolio → Job Market.** The frontend follows it (nav + 7-step journey, done 2026-11-29). Data hand-offs and how the target career is chosen: `plan.md` "System flow".
- SRDS module ownership (Table 1.1): Umer = Resume Analyzer, Skill Gap Analyzer, AI Portfolio Advisor + all frontend; Haiqa = Career Recommendation, Learning Path, Job Market + backend/API/database. Shared: skill dictionary, DB schema, integration.
- Only Python 3.14 is installed on this machine (`py -0p`) — and it works for the whole backend stack (Phase 0). Model loading is slow here (spaCy ~15–30 s, embeddings ~40 s): load once at startup.
- Frontend has no tests; backend has 120 pytest tests (§16).
- **Accounts / login (plan.md "Accounts and login", decided 2026-12-01):** Phases A1 (backend) and A2 (frontend) done. Guest-first start added in Phase U2. Not built: password reset / email verification (needs an email service), clean-up of old guest accounts (HANDOFF), admin panel (later). Visual browser check left to the user.
- Decide whether to remove spec references from user-facing text (CHANGES.md "Not changed").

## 14. SRDS compliance (frontend vs `SkillForge_AI_SRDS_Revised (2).pdf`, v1.1, 104 pages)

SRDS lives at `C:\Users\zunair\Downloads\SkillForge_AI_SRDS_Revised (2).pdf` (not in project). Key sections: 3.1 FRs (FR-01..77), 3.1.9 ERs, 3.3.1 screens (Table 3.25), 3.3.4 API (Table 3.27 — matches skillforgeApi.ts), 4 NFRs.

**Met:** FR-01 session profile; FR-09/10 upload + type/size/empty checks; FR-15/21 confirm/edit/discard flagged skills; FR-16/17/18 ATS 5-criteria breakdown + suggestions + disclaimer; FR-22..31 role select, matched/partial/missing, priority, separate market panel, FR-30 "insights unavailable"; FR-38..42 weighted score, rebalancing note, explanation; FR-51 "no resource found"; FR-52 ordered roadmap; FR-53..58 portfolio + FR-57 fallback; FR-64..69 market charts; FR-71 data-limitation notice + low-sample marking; FR-73 errors + retry; FR-77 responsive grids; NFR-S11 no secrets; NFR-S15 guidance disclaimers.

**Resolved by the 2026-11-25 redesign:** Tailwind adopted; plain language everywhere (2.4 / 4.3.2); simulation sliders removed (the Careers "What matters to you" sliders stay as a user feature); FR-50 topics shown; FR-08 "Delete my data" on Profile; education/experience now shown on Profile (FR-19 partly); FR-70 field filter added (category passed to overview); comparison roles no longer hard-coded.

**Gaps still to do:**
1. **FR-03/04** — no add/edit/remove for education, experience, projects (read-only lists on Profile).
2. **FR-12/19 Resume page** — extracted sections not shown on the Resume page itself (education/experience/projects only on Profile; since Phase 3 they are real data parsed from the resume).
3. **Table 3.25 Recommendations** — interests input only on Profile, not on the Careers page.
4. **FR-70** — no skill/location/period filters on Job market.
5. **FR-28** — "skills requested in postings but not in role profile" has no field in `MarketInsight` / not shown.
6. ~~**FR-06**~~ — done in the backend: `profile_skill.original_name` keeps the resume wording when the user edits a skill (not shown in the UI).
7. ~~FR-02/UC-13 accounts~~ — done (Phases A1 + A2). Optional / not required now: FR-72/UC-14 forecasting.

## 14b. UI decisions (user, 2026-11-25)

1. **Real-world naming:** no spec labels in the UI (no FR-xx, UC-xx, "SRDS Algorithm 5.x", "Table 5.16 Rule…", "Kahn's algorithm"). Use plain product language like real apps. Spec refs may stay in code comments only.
2. **Migrate styling to Tailwind CSS** (matches SRDS Tables 2.3/3.26).
3. **Full redesign** of look & feel. Step 1: mock up 2–3 visual directions, user picks one, then rebuild page by page.
4. **Colour theme: zinc + white** (**changing in plan Phase U1, 2026-12-01: one warm accent, orange-600 `#EA580C`, for buttons, progress and highlights; zinc for everything else; "partly there" amber softened**) (Tailwind zinc scale: 50 #fafafa, 100 #f4f4f5, 200 #e4e4e7, 300 #d4d4d8, 400 #a1a1aa, 500 #71717a, 600 #52525b, 700 #3f3f46, 800 #27272a, 900 #18181b, 950 #09090b). Primary = zinc-900 on white. Red/amber are used only to show skill status. Replaces the old teal #245F73 theme. Font: Inter.
5. Redesign mockups (dashboard, 3 layouts: A sidebar, B top nav, C guided journey) live in the claude.ai artifact https://claude.ai/artifact/T8zs4bcrnLEoPt7cn7t3jj. **User picked C — Guided journey** → implemented (see §8–§11).

## 15. Running in the browser

- `E:\h.pr\.claude\launch.json` → config `skillforge-frontend` (`npm --prefix "SkillForge AI/skillforge-frontend" run dev`, port 5173). Used by the Claude browser preview.
- Verified 2026-11-25 (after redesign): `npm run build` OK, `npm run lint` clean, all 9 pages render in example-data mode; light + dark; no horizontal overflow at 375 px or ~650 px widths.

## 16. Backend (`skillforge-backend`)

Status: **Phases 0–7 done** (2026-11-29); **accounts Phase A1 done** (2026-12-01, see below). Python 3.14.2 venv, FastAPI + SQLAlchemy 2 (SQLite `skillforge.db`, tables via `create_all` on startup — no migrations: after a model change delete `skillforge.db` and re-seed), 120 pytest tests (~4–15 min). **Startup:** the server answers in ~8 s; the AI models load in a background thread (~1 min, mostly importing PyTorch/spaCy) and AI endpoints answer 503 until then; `/api/health` → `models_status` off|loading|ready|failed. spaCy is imported only inside the loader (a top-level import in `skill_extractor.py` used to add ~19 s before the server could answer).

**app/**
| File | Purpose |
|---|---|
| `main.py` | FastAPI app, lifespan (`init_db`, upload dir, then if `LOAD_MODELS` starts a daemon thread `_load_models_in_background` → `load_models()`: builds `app.state.skill_dictionary`, `app.state.embedding_service`, `app.state.resume_analyzer` (spaCy via `load_spacy()`, tokenizer only), `app.state.skill_gap_service`, `app.state.learning_path_service` (resources read once via `load_resources`), sets `models_loaded=True`, `models_status`), CORS (`X-Session-Token`, `Authorization`, `Content-Type`; origins `CORS_ORIGINS` + `CORS_ORIGIN_REGEX` any localhost port), routers under `/api`, `GET /api/health` → `{status, models_loaded, models_status}` |
| `config.py` | `Settings` (pydantic-settings, `.env`): `DATABASE_URL`, `CORS_ORIGINS`, `UPLOAD_DIR`, `MAX_UPLOAD_MB`, `EMBEDDING_MODEL`, `SPACY_MODEL`, `CONFIG_VERSION`, `LOAD_MODELS` (default true; tests false), `CACHE_DIR` (`storage/cache`, saved vectors), `CORS_ORIGIN_REGEX`, `SEED_DIR`; `get_settings()`; `SCORING` = `ScoringConfig` (all weights/thresholds from plan §2) |
| `db.py` | engine (SQLite `PRAGMA foreign_keys=ON`), `SessionLocal`, `Base`, `init_db()`, `get_db()` |
| `ids.py` | `new_id(prefix)` → `prefix_<12 hex>`, `utcnow()` |
| `errors.py` | `not_found()`, `bad_request()`; handlers: validation → **400** plain string `detail` (our own `ValueError` messages from validators are shown as they are); unhandled → 500 generic |
| `security.py` | `hash_token` (sha256), `get_session_token` (Bearer first, else X-Session-Token; regex 16–128 chars, else **401** "Please log in to continue."), `find_session` (expired → deleted, None), `get_current_account` (no live session → 401 "Your login has ended…"), `get_owned_profile` (profile not of the logged-in account → **404** "Profile not found."; **every module route must use it**) |
| `passwords.py` | `hash_password` / `verify_password` (salted scrypt, stored `scrypt$n$r$p$salt$hash`), `DUMMY_HASH` (same timing for unknown emails) |
| `services/auth_service.py` + `api/auth.py` + `schemas/auth.py` + `models/account.py` | Accounts (FR-02): `UserAccount` (email unique lower-case, **nullable for guests**, password_hash ("!" for guests), `is_guest`, last_login_at); POST `/auth/guest` (201, `create_guest`) and POST `/auth/upgrade` (`upgrade_guest`: guest → member, same profile, old sessions deleted; 400 "This account already has a login.", 409 email taken); `AuthSession` (token_hash, expires_at); `profile.account_id` unique FK (one profile per account, cascade). Routes POST `/auth/register` (201, `{token, expires_at, account, profile_id}`; 400 plain validation msgs, 409 email taken), POST `/auth/login` (401 same msg for wrong email/password; 5 failures per email in 15 min → 429, in-memory), POST `/auth/logout`, GET `/auth/me` (`{account, profile_id}`, re-creates a deleted profile), DELETE `/auth/account`. Tokens `sf_auth_<random>`; remember-me 30 days else 24 h (settings `session_days_remember`, `session_hours`, `login_max_failures`, `login_window_minutes`). POST `/profiles` now only when the account has no profile (409) |
| `models/` | `profile.py` (Profile, ProfileEducation, ProfileExperience, ProfileProject), `resume.py` (Resume, AtsResult), `skill.py` (Skill, SkillAlias, SkillPrerequisite, ProfileSkill), `role.py` (CareerRole, RoleSkill), `skill_gap.py` (SkillGapReport, SkillGapItem), `learning.py` (LearningResource, ResourceSkill, LearningPath, LearningStep, StepResource). Deleting a Profile cascades to everything. |
| `schemas/` | `common.py` (`UtcDatetime` → ISO `...Z`, `OrmModel`), `profile.py` (ProfileOut — no token hash, ProfileIn, Education/Experience/ProjectOut, ProfileBundle, DeleteResult), `skill.py` (ProfileSkillOut/In, SkillsUpdate, `SKILL_CATEGORIES`), `role.py` (CareerRoleOut) |
| `api/` | `profiles.py` (POST 201, GET, PUT, DELETE `/profiles`, GET/PUT `/profiles/{id}/skills`), `roles.py` (GET `/roles` + `required_skills_count` = number of role_skill rows), `resume.py` (POST `/profiles/{id}/resume` 201, POST + GET `/profiles/{id}/resume/analysis`; 503 via `get_analyzer` while models load), `skill_gap.py` (POST `/profiles/{id}/skill-gap` `{role_id}` → `SkillGapReportOut`, `response_model_exclude_none` so unknown `posting_frequency` is omitted; 404 unknown role; 503 while models load) |
| `services/skill_gap_service.py` | Algorithm 5.2: pure `classify(role_skills, user_skills, dictionary, config)` → `GapItem`s (exact → matched 1.0; else max cosine of "name: description" skill vectors ≥ `T_PARTIAL` 0.55 → partial with `matched_with_skill`, else missing; Importance = α·I_role + (1−α)·F or I_role; severity 1 / 1−sim; priority bands; order: gaps by score, then matched). `SkillGapService.user_skills` (confirmed, active, in dictionary), `create_report` (saves report + items, summary, `market_data_used=False`), `latest_report(db, profile_id, role_id)`; Phase E3: `split_job_post(text)` (lines grouped by required/preferred × skills/other section), `job_post_skills(text)` (transient RoleSkill rows, required beats preferred; needs the service's `extractor` + `embeddings`), `create_job_report` (`JobPostTooVague` if < `MIN_JOB_POST_SKILLS`), shared `_save`; report table `role_id` nullable + `source` + `job_title`; since Phase E2 `market_data_used` = role has ≥ `MIN_ROLE_POSTS` posts, and `market_context(db, report, profile)` → (insights: gap skills seen in posts + up to 5 FR-28 extras the user lacks, notes say "sample job posts"; `MarketData`), `demand_level()`, `trend_text()` ("Up 12 points in 6 months") |
| `schemas/skill_gap.py` | `SkillGapRequest`, `SkillGapItemOut`, `GapSummary`, `MarketInsightOut`, `SkillGapReportOut.from_report(report)` |
| `services/learning_path/` | `sequencer.py` (Alg. 5.5, pure `sequence(targets, prerequisites, user_skill_ids, names)` → ordered `SequencedSkill`s + dropped cycle links: adds missing prerequisites (inherit highest needer priority, `prerequisite_for`), levels = longest chain, cycle → drop the dependency ON the lowest-priority skill, order level ↑ priority ↓ name), `relevance_scorer.py` (Alg. 5.4 `RelevanceScorer(resources, dictionary, embeddings, config)`: covered/text/topic, weights 0.4/0.3/0.3, candidates = tagged + top-10 by text, `best_for(skill)` ≥ 0.65, max 3; `Resource` dataclass), `service.py` (`LearningPathService.create_path`: reuses latest gap report unless skills changed since, reasons, `weeks_for` = ceil(hours/8) min 1, 2 if unknown; saves path/steps/step_resources; `load_resources(db)`) |
| `models/market.py` + `services/market/job_data.py` | **Job-post data (Phase E2, SRDS Table 5.9):** tables `data_source` (type synthetic/dataset/api/manual, licence note, collected_at, record_count), `job_posting` (role_id nullable, skill_ids JSON), `role_market_stat` (post_count, recent/previous 6-month counts, period, `synthetic_only`), `skill_market_stat` (frequency, recent/previous frequency, `in_role_profile`). `read_job_file` (lists every problem → `JobDataError`), `load_title_rules` / `map_title` (first matching regex; role not in DB → unmapped but remembered), `dedupe_key` (company + title + text), `split_post_sections` (lines under Requirements/Nice to have… = skills section), `post_skill_ids` (same SkillExtractor + normalizer as resumes, confirmed only), `load_job_posts` (replaces the source, returns `LoadSummary`), `rebuild_market_stats` (windows counted back from the newest post; `role_skill.posting_frequency` only when ≥ `MIN_ROLE_POSTS`), `remap_roles` |
| `api/learning_path.py` + `schemas/learning.py` | POST `/profiles/{id}/learning-path` `{role_id}` → `LearningPathOut` (exclude_none); 404 unknown role; 503 while models load |
| `nlp/skill_normalizer.py` | `normalize_text` (lower + collapse spaces, keeps punctuation), `find_skill_exact` (DB lookup by name or alias), `custom_skill_id`, `clean_term` (strips versions "Python 3.11"→"python"), `normalize_candidates(cands, dictionary, embeddings, config)` → `NormalizedSkill` list: exact → 1.0 confirmed; else best name/alias similarity ≥ T_SKILL_MATCH 0.80 confirmed, ≥ T_FLAG_MIN 0.55 flagged as the *suggested* skill ("Your resume says "X". We think this might be Y."), else dropped; dedupe per skill |
| `nlp/skill_extractor.py` | `SkillExtractor(dictionary, nlp)`: PhraseMatcher LOWER for names/aliases + ORTH for case-sensitive names (Skills section only); longest span wins; `find_exact(text, section)`, `extract(sections, header)` (+ Skills-section leftovers split on commas/bullets/pipes, skipping chunks with an exact hit, generic labels, filler words) → `Candidate(text, section, skill_id?)`. **Negation / intent (Phase E1):** `is_negated(text, pos)` looks at the same sentence before a mention (cut at but/however/although/while…), last 8 words: "no (prior) experience/knowledge", "not familiar/experienced", "unfamiliar", "never used", "don't know", "currently learning", "planning/want/would like/eager/hoping to learn", "interested in learning", or a sentence starting "Learning:" → the mention is left out (also leftover Skills-section terms); `extract(..., skipped=list)` collects them for the stages |
| `services/resume_analyzer/` | `validator.py` (Table 5.16: ext + signature → 415, size → 413, can't open/password → 422), `text_extractor.py` (`extract(file_type, bytes)` → `ExtractedDoc(text, pages)`; PyMuPDF sorted text / python-docx body order incl. tables + header; cleanup: bullets, hyphen joins, repeated page lines, page numbers), `sections.py` (`split_sections` → `Sections(header, by_name, headings)`, `heading_of`), `ats_scorer.py` (`score_resume` → 5 criteria × 4 checks, total, suggestions; regexes EMAIL/PHONE/LINK/dates), `entries.py` (parse education/experience/projects), `service.py` (`ResumeAnalyzerService.upload/analyse/latest_result`, skill merge, entry save, file + text deletion; `analyse` times 6 real stages with `_StageTimer` → `AnalysisOutcome.stages` (`Stage(key, label, ms, detail)`), returned as `AnalysisResult.stages` (`schemas/resume.py` `AnalysisStage`)) |
| `nlp/embedding_service.py` | `EmbeddingService(model_name, cache_dir=None)`: loads from the local HF cache first (`local_files_only`, no online check), `encode(texts)` → unit float32 vectors (384-d), `encode_cached(texts)` (vectors for fixed lists saved as `emb_<hash>.npy` in `cache_dir`; used for skills, aliases, resources), `similarity(a, b)` |
| `nlp/skill_dictionary.py` | `SkillDictionary.from_db(db)` / `.from_seed(data)`: `term_embeddings` + `best_term_match(vec)` (one vector per name and alias, used by the normalizer); `skills` (DictSkill: id, name, category, description, topics, case_sensitive), `lookup(text)` (exact name/alias), `terms()` (SkillTerm list for the Phase 3 PhraseMatcher), `prerequisites` {skill: [required]}, `attach_embeddings(service)` (vector per skill from "name: description"), `vector(id)`, `most_similar(vec, k)` |
| `seed.py` | `load_seed_files`, `validate` (ids, categories, alias clashes, unknown skills, frontend role ids, cycles via `find_cycle`), `upsert` (idempotent; aliases + prerequisites replaced; role skills keep `posting_frequency`; stale DB rows reported, not deleted) → `SeedCounts` |
| `services/profile_service.py` | create/update/delete profile (delete also removes `UPLOAD_DIR/<profile_id>/`), `get_bundle`, `replace_skills`, `skill_out`, `active_skills` |

**Skill list rules (PUT /skills = full replace):** rows matched by `profile_skill_id` are updated; a renamed skill re-resolves its dictionary `skill_id`, sets `user_edited`, keeps `original_name` (FR-06); new entries get source `user` and keep the browser's `ps_` id if it's unused anywhere; rows left out are **soft-deleted** (`removed_by_user`) and hidden, so resume re-analysis won't bring them back; duplicate names dropped; `source`/`original_name` are server-owned. Terms not in the dictionary have `skill_id` null in the DB and are returned as `custom_<name>`.

**Resume analysis rules:** one unanalysed upload per profile (a new upload replaces it); files stored at `UPLOAD_DIR/<profile_id>/<resume_id>.<ext>` and deleted after analysis (success or failure), `extracted_text` cleared; < `MIN_WORDS` → 422 pointing to the Skills page. **Response `extracted_skills` = the profile's FULL active skill list after merging** (the frontend replaces its list with it). Merge: user skill found in resume → source `both`; skills removed or renamed by the user are not re-added; earlier resume skills kept. Education/experience/projects with source `resume` are replaced on each analysis. Typical analysis time 0.6 s.

**Seed data (`data/seed/`, drafted by Claude, team must review `REVIEW.md` before demos):** 156 skills / 495 aliases (15 everyday-word aliases such as spring, cv, rest removed in Phase 3) (10 categories; `case_sensitive: true` for Go, C, R, Swift), 5 roles = the frontend's role ids, titles and descriptions (14–15 skills each, required/preferred/bonus), 105 prerequisite links (no cycles), 125 free learning resources (2–4 for each of the 56 skills a role needs incl. prerequisites; URLs auto-checked 2026-11-29: 122 OK, 3 block scripts). Close tools are grouped as aliases of one skill (vite→Webpack, cypress→Playwright, keras→TensorFlow, github→Git, grafana→Prometheus, embeddings→Vector Databases…).

**Tests:** `tests/conftest.py` sets `DATABASE_URL`/`UPLOAD_DIR` to a temp folder and `LOAD_MODELS=false` before importing the app, recreates tables per test and adds two test accounts (`acc_test_a`/`acc_test_b` with live sessions for `TOKEN_A`/`TOKEN_B`, no usable password), resets the login limit; helpers `auth(token)`, `TOKEN_A`, `TOKEN_B`, `SEED_DIR`; fixtures `client`, `db`, `profile_id`, `seed_data` (session), `seeded` (upserts real seed files), `embedding_service`, `skill_dictionary`, `skill_extractor`, `analyzer`, `gap_service`, `seed_resources`, `learning_service` (session — real models, loaded once), `live_client` (client + seeded DB + all three model services on `app.state`); `FIXTURES` = sample resume folder.

**Frontend follow-ups:** done in Phase 6 (`reloadProfileDetails` after analysis; `SkillGapItem.importance` includes `'bonus'`).

**Job-post data (Phase E2):** `data/jobs/sample_job_posts.json` = 974 SYNTHETIC posts (10 role families × 92 incl. the 5 planned E4 roles backend/mobile/data analyst/cybersecurity/**data engineer**, 35 unmapped titles, 19 duplicates), Dec 2025 to Nov 2026, Pakistan cities + Remote, made-up companies. Loaded: 955 stored, 460 mapped (92 per current role), 460 waiting for E4 roles, 9 posts without skills, 8.1 skills per post. **Always call it sample job data.** Settings: `MIN_ROLE_POSTS` 30, `TREND_WINDOW_DAYS` 182, `TREND_MIN_WINDOW_POSTS` 15, `DEMAND_HIGH` 0.60, `DEMAND_MODERATE` 0.30, `TREND_RISING` 0.08, `MAX_EXTRA_INSIGHTS` 5, `EXTRA_INSIGHT_MIN_FREQ` 0.15.

**Calibrated settings:** `T_PARTIAL` 0.65 → **0.55** (Phase 4, measured on 36 skill pairs; unrelated ≤ 0.49). `RELEVANCE_THRESHOLD` 0.65 kept (Phase 5: tagged resources median 0.83, others median 0.35). To tune in evaluation: week estimates sum all kept resources' hours (generous).

---

## Change log

Add one line per change: `YYYY-MM-DD — what changed — files`.

- 2026-11-25 — Created CLAUDE.md from full analysis of the project — `CLAUDE.md`
- 2026-11-25 — Installed deps, build + lint verified, added browser launch config, added SRDS compliance review (§14, §15) — `.claude/launch.json`, `CLAUDE.md`
- 2026-11-25 — UI decisions recorded (§14b): real-world naming, Tailwind, full redesign, zinc + white theme; 3 dashboard mockups made in a design artifact — `CLAUDE.md`
- (earlier, before CLAUDE.md) — Bug fixes and cleanup listed in `SkillForge AI/CHANGES.md`
- 2026-11-25 — **Guided-journey redesign**: Tailwind v4 + zinc/white theme, top-nav AppShell, 5-step journey (`utils/journey.ts`, `Components/Journey`), UI primitives, every page and component rewritten in plain language, simulation controls removed, target role persisted (`roleChosen`), Delete my data on Profile, theme-aware charts. Deleted `StatusBadge.tsx`, `clickable.ts` — `src/**`, `vite.config.ts`, `index.html`, `package.json`
- 2026-11-25 — **Visual refresh after the Dribbble reference** (zinc + white kept): Unsplash nature photography (`utils/photos.ts`, `UI/Photo`), new landing page, photo next-step card, thin-bar journey tracker, pill buttons, LogoMark wordmark, switch toggle, lighter headline weights, `rounded-2xl` cards; removed uppercase eyebrows, icon squares and bold headings — `src/**`
- 2026-11-25 — Resume page: photo "What you'll get" tile beside the upload box on first visit; decided against photo headers on tool pages — `src/Pages/ResumeAnalyzerPage.tsx`
- 2026-11-29 — Backend plan written for Resume Analyzer, Skill Gap Analyzer, Learning Path Generator (no code yet) — `SkillForge AI/BACKEND_PLAN.md`, `CLAUDE.md`
- 2026-11-29 — Replaced BACKEND_PLAN.md with `plan.md` (decisions final, phase checklists for Claude Code) — `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-11-29 — plan.md: added Background section (project, what's done, what's being built now) — `SkillForge AI/plan.md`
- 2026-11-29 — plan.md: added System flow section (Resume → Skills → Skill Gaps → Career → Learning → Portfolio → Job Market) and frontend reorder tasks in Phase 6 — `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-11-29 — Frontend reordered to the system flow: nav order, 7-step journey (`utils/journey.ts`, `stepLabel`, `TOTAL_STEPS`), Skill gaps before Careers, "Choose this career" → learning plan (`chooseCareer`), second card button "See skill gaps" (`onViewGaps`), Portfolio → Job market → My journey footers, journey flags in localStorage — `src/utils/journey.ts`, `src/API_Client/client.ts`, `src/context/ProfileContext.tsx`, `src/Components/Layout/AppShell.tsx`, `src/Components/Journey/JourneySteps.tsx`, `src/Components/Recommendations/RoleRecommendationCard.tsx`, `src/App.tsx`, all journey pages
- 2026-11-29 — **Backend Phase 0 done**: venv on Python 3.14.2, all deps install, `check_models.py` passes (0.547 vs 0.072); pinned `requirements.txt`, README. Git repo initialised at `E:\h.pr` (author Muhammad Zunair, remote Skill_forge), root `.gitignore`, frontend `.env.example` — `SkillForge AI/skillforge-backend/**`, `.gitignore`, `SkillForge AI/skillforge-frontend/.env.example`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-11-29 — **Backend Phase 1 done**: FastAPI skeleton (config, db, ids, errors, security), all ORM models, profile + skills + roles + health endpoints, 22 passing tests, README; new §16 Backend — `SkillForge AI/skillforge-backend/app/**`, `tests/**`, `.env.example`, `storage/uploads/.gitkeep`, `README.md`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-11-29 — **Backend Phase 2 done**: seed data (156 skills, 5 roles, 105 prerequisites, 125 checked resource URLs, REVIEW.md), `app/seed.py` + `scripts/seed_db.py` (validated, idempotent), `EmbeddingService`, `SkillDictionary` loaded at startup (`LOAD_MODELS`), `Skill.case_sensitive`, 33 tests — `SkillForge AI/skillforge-backend/data/seed/**`, `app/seed.py`, `app/nlp/*`, `app/main.py`, `app/config.py`, `app/models/skill.py`, `scripts/seed_db.py`, `tests/conftest.py`, `tests/test_seed.py`, `README.md`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-11-29 — **Backend Phase 3 done (Resume Analyzer)**: validator, PDF/DOCX text extraction + cleanup, section detection, spaCy PhraseMatcher skill extraction, embedding normalizer (flags borderline terms), ATS scorer (5×4 checks + suggestions), education/experience/projects parsing, upload/analysis endpoints with skill merge and file deletion, 5 fictional sample resumes, 67 tests; removed 15 ambiguous aliases — `SkillForge AI/skillforge-backend/app/services/resume_analyzer/**`, `app/nlp/skill_extractor.py`, `app/nlp/skill_normalizer.py`, `app/nlp/skill_dictionary.py`, `app/api/resume.py`, `app/schemas/resume.py`, `app/main.py`, `data/seed/skills.json`, `data/seed/REVIEW.md`, `scripts/make_sample_resumes.py`, `tests/**`, `README.md`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-11-29 — Progress review: re-ran backend tests (67 passed, 3 min 26 s) and checked 3 sample resumes through the API; fixed outdated lines (7-step journey, test status, backend status) — `CLAUDE.md`
- 2026-11-29 — **Backend Phase 4 done (Skill Gap Analyzer)**: Algorithm 5.2 (`classify`, priorities, summary), POST `/profiles/{id}/skill-gap`, reports + items saved, T_PARTIAL calibrated 0.65 → 0.55, 13 new tests (80 total) — `SkillForge AI/skillforge-backend/app/services/skill_gap_service.py`, `app/schemas/skill_gap.py`, `app/api/skill_gap.py`, `app/main.py`, `app/config.py`, `tests/test_skill_gap.py`, `tests/conftest.py`, `README.md`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-11-29 — **Backend Phase 5 done (Learning Path Generator)**: sequencer (prerequisites, levels, cycle breaking), relevance scorer (Alg. 5.4, threshold 0.65 checked on data), LearningPathService (reuses fresh gap report, reasons, week estimates, saves path), POST `/profiles/{id}/learning-path`, 15 new tests (95 total) — `SkillForge AI/skillforge-backend/app/services/learning_path/**`, `app/schemas/learning.py`, `app/api/learning_path.py`, `app/main.py`, `tests/test_learning_path.py`, `tests/conftest.py`, `README.md`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-11-29 — **Phase 6 done (frontend connected)**: backend port 8001; `isModuleLive`/`ModuleId` + `VITE_LIVE_MODULES=profile,resume,gaps,learning`; API functions switch per module; `ExampleDataNote` on Careers/Portfolio/Job market; `reloadProfileDetails` after resume analysis; `importance` type includes `bonus`; build + lint pass; frontend request sequence replayed against the live backend (browser walk-through left to the user: Claude in Chrome not installed) — `skillforge-frontend/.env.example`, `src/API_Client/client.ts`, `src/API_Client/skillforgeApi.ts`, `src/API_Client/types.ts`, `src/context/ProfileContext.tsx`, `src/Pages/ResumeAnalyzerPage.tsx`, `src/Pages/RecommendationsPage.tsx`, `src/Pages/PortfolioAdvisorPage.tsx`, `src/Pages/MarketAnalyticsPage.tsx`, `src/Components/Common/ExampleDataNote.tsx`, backend `README.md`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-11-29 — **Phase 7 done (finish)**: full backend README (requirements, setup, seed, run, whole app, test, configuration + scoring tables, API table, code map), root `README.md` for GitHub, `SkillForge AI/HANDOFF.md` (seed review, settings to tune, ER-08/ER-09, limitations), backend `.env.example` complete; CORS also accepts any localhost port in development (`CORS_ORIGIN_REGEX`) after the user's browser on Vite port 5174 was blocked; fresh-clone check — `README.md`, `SkillForge AI/HANDOFF.md`, `skillforge-backend/README.md`, `.env.example`, `app/config.py`, `app/main.py`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-11-29 — Teammate setup guide `SkillForge AI/SETUP_GUIDE.pdf` (generator `skillforge-backend/scripts/make_setup_guide.py`; .gitignore exception). Fresh-clone reinstall check still to do ON E: (C: is full; never use C: for storage) — `SkillForge AI/SETUP_GUIDE.pdf`, `scripts/make_setup_guide.py`, `.gitignore`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-11-29 — **Faster backend startup**: models load in a background thread (server answers in ~8 s instead of ~50-90 s; AI endpoints 503 until ready; health `models_status`), spaCy import made lazy (was ~19 s at import), embedding model read from the local cache without the online check, skill/alias/resource vectors cached in `storage/cache/` (gitignored), 2 new tests (97); README, HANDOFF, `.env.example` and SETUP_GUIDE.pdf updated (HF_HUB_OFFLINE step no longer needed) — `app/main.py`, `app/config.py`, `app/nlp/embedding_service.py`, `app/nlp/skill_extractor.py`, `app/nlp/skill_dictionary.py`, `app/services/learning_path/relevance_scorer.py`, `tests/test_startup.py`, `tests/test_api_profiles.py`, `.gitignore`, docs
- 2026-11-29 — Example-data labelling everywhere (user request): stronger note wording ("This is example data. This part of SkillForge is currently being built…"), compact note in My journey's Best-fit careers card, "Top career fit (example)" stat label, "Example" tag in the top nav for Careers, Portfolio, Job market; `isUnbuiltModule()` in client.ts — `src/Components/Common/ExampleDataNote.tsx`, `src/Components/Layout/AppShell.tsx`, `src/Pages/DashboardPage.tsx`, `src/API_Client/client.ts`, `CLAUDE.md`
- 2026-11-29 — Setup guide: section 2 now has Option A (ZIP file from Zunair: extract to Documents, folder Skill_forge, ZIP has no .venv/node_modules/db/.env) and Option B (git clone); section 7 explains updating from a new ZIP; 6 pages. Shareable ZIP built with `git archive --prefix=Skill_forge/` to `E:\SkillForge_AI.zip` (not in the repo) — `scripts/make_setup_guide.py`, `SkillForge AI/SETUP_GUIDE.pdf`, `CLAUDE.md`
- 2026-11-29 — Fresh install from the shared ZIP verified on E: (all guide steps, 97 tests, frontend build/lint OK); test copy deleted; tip for a stuck pip: rerun with `--timeout 60 --retries 10` — `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-12-01 — **Accounts Phase A1 done (backend)**: email + password accounts, scrypt hashes, login sessions table, `/auth` register/login/logout/me/account, profiles owned by account (replaces anonymous session hash), wrong-password limit, 16 new tests (113 pass); dev DB deleted + re-seeded; README/HANDOFF/plan updated — `skillforge-backend/app/models/account.py`, `app/passwords.py`, `app/schemas/auth.py`, `app/services/auth_service.py`, `app/api/auth.py`, `app/security.py`, `app/models/profile.py`, `app/models/__init__.py`, `app/schemas/profile.py`, `app/services/profile_service.py`, `app/api/profiles.py`, `app/config.py`, `app/main.py`, `tests/conftest.py`, `tests/test_auth.py`, `tests/test_api_profiles.py`, `README.md`, `SkillForge AI/HANDOFF.md`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-12-01 — **Accounts Phase A2 done (frontend login)**: Log in / Sign up pages, login gate with return to the page, header account menu, landing buttons for logged-out visitors, "Upload your resume to see …" on result pages, Delete my account; login token replaces the anonymous session token (localStorage or sessionStorage), 401 ends the login in the app; pretend login in example-data mode — `src/API_Client/client.ts`, `src/API_Client/skillforgeApi.ts`, `src/API_Client/types.ts`, `src/context/ProfileContext.tsx`, `src/App.tsx`, `src/Components/Layout/AppShell.tsx`, `src/Components/Layout/AccountMenu.tsx`, `src/Components/Auth/AuthLayout.tsx`, `src/Components/Common/NeedsResume.tsx`, `src/utils/auth.ts`, `src/Pages/LoginPage.tsx`, `src/Pages/SignupPage.tsx`, `src/Pages/LandingPage.tsx`, `src/Pages/ProfilePage.tsx`, `src/Pages/DashboardPage.tsx`, `src/Pages/SkillGapPage.tsx`, `src/Pages/LearningPathPage.tsx`, `src/Pages/RecommendationsPage.tsx`, `src/Pages/PortfolioAdvisorPage.tsx`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-12-01 — UI refresh planned (phases U1–U3 in plan.md): orange-600 accent, sidebar layout, separate landing page, guest-first accounts, CVPilot-style landing page — `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-12-01 — **UI Phase U1 done (quick fixes)**: new orange favicon (+ PNG and Apple touch icon), page titles with "|" per page, small "Upload a new resume" button after an analysis, orange accent tokens applied to buttons/progress/highlights with a softer "partly there" amber — `public/favicon.svg`, `public/favicon-32.png`, `public/apple-touch-icon.png`, `index.html`, `src/index.css`, `src/App.tsx`, `src/utils/ui.ts`, `src/utils/chartTheme.ts`, `src/Components/UI/primitives.tsx`, `src/Components/Journey/JourneySteps.tsx`, `src/Components/Resume/AtsScoreCard.tsx`, `src/Components/Layout/AppShell.tsx`, `src/Components/Layout/AccountMenu.tsx`, `src/Components/Recommendations/RoleRecommendationCard.tsx`, `src/Pages/ResumeAnalyzerPage.tsx`, `src/Pages/SkillGapPage.tsx`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-12-01 — **UI Phase U2 done (sidebar + guest first)**: guest accounts (`/auth/guest`, `/auth/upgrade`, `is_guest`, nullable email, 7 tests; dev DB rebuilt), left sidebar layout with slide-in menu on phones, separate PublicShell for landing/login/signup, "Get started" opens the app as a guest, Sign up saves a guest's progress, AccountMenu removed — backend `app/models/account.py`, `app/schemas/auth.py`, `app/services/auth_service.py`, `app/api/auth.py`, `tests/test_auth.py`, `README.md`; frontend `src/App.tsx`, `src/Components/Layout/AppShell.tsx`, `src/Components/Layout/PublicShell.tsx`, `src/Components/Layout/Switch.tsx`, `src/utils/theme.ts`, `src/context/ProfileContext.tsx`, `src/API_Client/skillforgeApi.ts`, `src/API_Client/types.ts`, `src/Pages/LandingPage.tsx`, `src/Pages/SignupPage.tsx`, `src/Pages/LoginPage.tsx`, `src/Pages/ProfilePage.tsx`, `README.md`; `SkillForge AI/HANDOFF.md`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-12-01 — **UI Phase U3 done (landing page rebuild)** except the Canva hero image: hero with HeroPreview, Why you need SkillForge, four steps, How it works with previews, FAQ, photo CTA; backend suite 120 passed — `src/Pages/LandingPage.tsx`, `src/Components/Landing/Previews.tsx`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-12-01 — Landing hero uses the Canva illustration `public/hero-illustration.png` (fallback `HeroPreview`); file to be downloaded from Canva by the user — `src/Pages/LandingPage.tsx`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-12-02 — Hero illustration saved: exported from Canva (wrapper design DAHci_PU6Q0) at 1600×1205, stored as `public/hero-illustration.webp` (23 KB), `LandingPage` points at it; UI refresh U1–U3 complete; build + lint OK — `public/hero-illustration.webp`, `src/Pages/LandingPage.tsx`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-12-02 — Test run: backend 120 passed, full API flow OK, all 49 frontend modules compile; found the localhost ~2 s delay (not fixed yet). Removed the "Free career guidance for students" pill from the landing hero (looked AI-made); theme rework noted for later — `src/Pages/LandingPage.tsx`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-12-02 — Team fix board (Excalidraw) reviewed against the app; open fixes and the LLM decision recorded — `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-12-02 — Internal evaluation round planned from the team's module document: phases E0–E7 in plan.md; Career Recommendation moved out of "later" — `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-12-02 — **Phase E0 done**: API URL `localhost` → `127.0.0.1` (0.21 s → 0.01 s per request), frontend README port fixed (said 8000), SETUP_GUIDE.pdf rebuilt; long dashes removed from visible text ("Not yet" stats, "Not needed" priority, "2022 to 2024" dates, mock text); no-dash rule added to §12 — `skillforge-frontend/.env`, `.env.example`, `README.md`, `src/API_Client/client.ts`, `src/API_Client/mockData.ts`, `src/Pages/DashboardPage.tsx`, `src/Pages/ProfilePage.tsx`, `src/Components/Gaps/SkillGapTable.tsx`, `skillforge-backend/README.md`, `scripts/make_setup_guide.py`, `SkillForge AI/SETUP_GUIDE.pdf`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-12-02 — **Phase E1 done (Resume Analyzer)**: negation / intent check leaves out skills the resume says are unknown or only planned (`is_negated`); POST `/resume/analysis` returns real `stages`; Resume page shows the `AnalysisAgents` processing view (real stages played back, Skip, reduced-motion safe) instead of the fake staged spinner; `LoadingSpinner` simplified; CSS-only animation decision; `.gitattributes` marks PDFs/images/docx as binary; 23 new tests (143 pass) — backend `app/nlp/skill_extractor.py`, `app/services/resume_analyzer/service.py`, `app/schemas/resume.py`, `app/api/resume.py`, `tests/test_resume_units.py`, `tests/test_api_resume.py`, `README.md`; frontend `src/Components/Resume/AnalysisAgents.tsx` (new), `src/Components/Common/LoadingSpinner.tsx`, `src/Pages/ResumeAnalyzerPage.tsx`, `src/API_Client/types.ts`, `src/API_Client/mockData.ts`, `src/API_Client/skillforgeApi.ts`, `src/index.css`; `.gitattributes`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-12-02 — **Phase E2 done (sample job-post data for the skill gap)**: 974 synthetic posts + generator, source-neutral format, title rules, loader script with data-quality summary, 4 new tables, posting frequencies + market insights (incl. FR-28 observations) in the skill gap, `market_data` source info; frontend labels everything "sample job posts" (new `sampleMarket` disclaimer, extras list); README/HANDOFF/SETUP_GUIDE updated — backend `app/models/market.py` (new), `app/models/__init__.py`, `app/services/market/` (new), `app/services/skill_gap_service.py`, `app/schemas/skill_gap.py`, `app/api/skill_gap.py`, `app/config.py`, `data/jobs/*` (new), `scripts/load_job_posts.py` + `scripts/make_sample_job_posts.py` (new), `scripts/make_setup_guide.py`, `tests/test_job_data.py` (new), `README.md`; frontend `src/API_Client/types.ts`, `src/API_Client/mockData.ts`, `src/Components/Gaps/MarketInsightsPanel.tsx`, `src/Components/Gaps/SkillGapTable.tsx`, `src/Components/Layout/DisclaimerBanner.tsx`, `src/Pages/SkillGapPage.tsx`; `SkillForge AI/HANDOFF.md`, `SkillForge AI/SETUP_GUIDE.pdf`, `SkillForge AI/plan.md`, `CLAUDE.md`
- 2026-12-02 — **Phase E3 done (paste a job post + visual skill gap report)**: POST skill-gap accepts `{job_description, job_title?}` (required vs nice-to-have parts, same extractor, 400 if < 3 known skills); report `role_id` nullable + `source` + `job_title` (dev DB rebuilt; old one kept as `skillforge.db.bak-before-e3`, ignored by git); Skill gaps page: career / job-post toggle, why line per skill, source line under the match card, skills-by-area chart, count-up match % and growing bars (reduced-motion safe); `utils/motion.ts`; checked visually with the new `scripts/screenshot_app.py` (headless Edge): fixed empty chart on first load (script timing), chart legend order + overlapping axis title, shorter why line, nice-to-have no longer "High priority" — backend `app/schemas/skill_gap.py`, `app/models/skill_gap.py`, `app/services/skill_gap_service.py`, `app/api/skill_gap.py`, `app/errors.py`, `app/main.py`, `app/config.py`, `tests/conftest.py`, `tests/test_skill_gap.py`, `README.md`; frontend `src/Pages/SkillGapPage.tsx`, `src/Components/Gaps/SkillGapTable.tsx`, `src/Components/Gaps/GapCategoryChart.tsx` (new), `src/utils/motion.ts` (new), `src/API_Client/types.ts`, `src/API_Client/skillforgeApi.ts`; `.gitignore`, `SkillForge AI/plan.md`, `CLAUDE.md`
