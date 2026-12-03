# Hand-off: what the team still needs to do

Backend phases 0–7 of `plan.md` are done (2026-11-29). The Resume Analyzer, Skill Gap Analyzer and Learning Path Generator run on the backend and the frontend uses them. This list is what people still need to check, tune and evaluate.

## 1. Review the seed data (before any demo)

Work through **`skillforge-backend/data/seed/REVIEW.md`** and sign it off:

- [ ] Open all 125 learning resource links. All were reachable on 2026-11-29 except three that block scripts (W3C, Harvard Stat 110, Tableau training); check those in a browser. Confirm each is free, in English and actually teaches the skill. Adjust `estimated_hours`.
- [ ] Check each role's skill list and required / preferred / bonus levels (`roles.json`).
- [ ] Check the prerequisite links (`prerequisites.json`): too many make learning plans long.
- [ ] Confirm the grouping decisions (close tools are aliases of one skill, e.g. Vite → Webpack, Keras → TensorFlow, GitHub → Git) and the case-sensitive names (Go, C, R, Swift).
- [ ] Check no alias is an everyday word (15 were removed already, e.g. "spring", "cv", "rest").

After editing any seed file: run `scripts\seed_db.py` (it validates the files) and restart the server.

## 2. Settings to tune during evaluation

All in `skillforge-backend/app/config.py` (`ScoringConfig`). The SRDS (p. 81) leaves values to be fixed during implementation and evaluation.

| Setting | Now | Evidence so far | What to check |
|---|---|---|---|
| `T_PARTIAL` | 0.55 | 36 skill pairs: unrelated ≤ 0.49, related 0.58–0.80 (0.65 marked most related pairs "missing") | Partial/missing decisions against expert labels |
| `T_SKILL_MATCH` / `T_FLAG_MIN` | 0.80 / 0.55 | "Postgres DB" → PostgreSQL 0.89, "Neural nets" → Deep Learning 0.91, "Cooking" dropped 0.38 | Precision/recall of extracted skills (ER-08) |
| `RELEVANCE_THRESHOLD` | 0.65 | Tagged resources median 0.83 (p10 0.72); others median 0.35 (p90 0.54) | Resource relevance vs manual judgement (ER-09) |
| `ATS_WEIGHTS`, `ATS_LOW_SCORE` | plan values | Strong sample 100, weak sample 15 | Scores on real (anonymised, consented) resumes |
| `ALPHA` | 0.6 | used since Phase E2 with the **sample** job posts (92 per role) | Re-check once a real dataset replaces the sample data |
| `PRIORITY_HIGH` | > 0.6 (strict since Phase E3) | a missing nice-to-have scores exactly 0.6 and was shown as high | Do users agree with which gaps are "high"? |
| `REC_WEIGHTS` | 0.40 / 0.30 / 0.20 / 0.10 | plan values; with the sample data every role has 92 posts, so job demand adds the same 20 points to every career | Re-check with real data; do users agree with the top 3? |
| `REC_SIM_LOW` / `REC_SIM_HIGH` | 0.10 / 0.70 | 7 hand-made profiles each rank their own career first | Check on real (consented) profiles |
| `MIN_ROLE_POSTS` | 30 | sample data has 92 posts per role | With real data: is 30 enough for stable frequencies? |
| `DEMAND_HIGH` / `DEMAND_MODERATE` / `TREND_RISING` | 0.60 / 0.30 / +8 points | chosen for the sample data | Compare with how people read "high demand" |
| Week estimates (`HOURS_PER_WEEK` = 8) | sums the hours of every kept resource | ML Engineer plan = 44 weeks: generous | Consider counting only the top resource per step |

## 3. Evaluation still to do

- [ ] **ER-08** — skill extraction precision/recall on a labelled resume set.
- [ ] **ER-09** — learning resource relevance against manual judgement.
- [ ] Other ER items in the SRDS that depend on the modules not built yet.
- Use only fictional or consented, anonymised resumes (NFR-S14).

## 4. Modules not built yet

AI Portfolio Advisor and Job Market Analytics (next project phase). The Career Recommendation Engine is live since Phase E4/E5. (The job-post data for the skill gap and the career demand factor exists since Phase E2 as **sample data**: see below.) In the app, Portfolio and Job market show a "Coming in the next phase" screen and a "Soon" tag in the sidebar, and the journey counts 5 steps. Their old example-data pages are still in the code (`PortfolioAdvisorPage`, `MarketAnalyticsPage`): when a module is built, remove `soon: true` from its step in `src/utils/journey.ts` and add it to `VITE_LIVE_MODULES` in the frontend `.env`.

## 5. Known limitations

- **The job-post data is SYNTHETIC sample data** (`data/jobs/sample_job_posts.json`, 974 posts written by `scripts/make_sample_job_posts.py`, made-up companies). Skill-gap priorities and "what employers are asking for" use it, and the app labels it "sample job posts". It is **not evidence about the real job market**: say so in the report and the demo. Before the final evaluation, replace it with a real public dataset (check the licence; convert to the format in `data/jobs/README.md`; `type: "dataset"`). No code change is needed.
- Since Phase E4 all 10 roles have 92 sample posts each, so the job-demand factor in career recommendations is the same for every career (it can't change the order until real data arrives).
- `experience_level` is stored and mentioned in the explanation but is not a scoring factor (Algorithm 5.3 has none for it).
- **The AI features need about a minute after startup** (importing PyTorch / sentence-transformers). The server itself answers in about 8 s (models load in the background, vectors are cached in `storage/cache/`); until the models are ready, resume analysis, skill gaps and learning plans answer "still starting up".
- **No database migrations** (SQLite + `create_all`). Add Alembic before switching to PostgreSQL.
- **Parsing is heuristic.** Education, experience and projects parsing works on common layouts; unusual layouts may miss entries (users can still add skills by hand).
- **Accounts (FR-02)** use email + password. No password reset or email verification yet (needs an email service); the wrong-password limit is kept in memory, so it resets when the server restarts. **Guest accounts** ("Get started" without signing up) are never cleaned up automatically, and creating them isn't rate-limited: add a clean-up job for old guests (e.g. no login for 30 days) and a limit before any public deployment.
- **Port 8001** is used for the backend on the development machine because 8000 is taken by another project.
- **Development CORS** accepts any localhost port; set `CORS_ORIGIN_REGEX` empty for production.
