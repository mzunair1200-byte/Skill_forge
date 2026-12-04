# Hand-off: what the team still needs to do

Backend phases 0–7 of `plan.md` are done (2026-11-29), and the internal evaluation round E0–E7 (2026-12-03). The Resume Analyzer, Skill Gap Analyzer, Career Recommendation Engine and Learning Path Generator run on the backend and the frontend uses them. For the evaluation demo follow **`DEMO.md`**. This list is what people still need to check, tune and evaluate.

## 1. Review the seed data (before any demo)

Work through **`skillforge-backend/data/seed/REVIEW.md`** and sign it off:

- [ ] Open all 125 learning resource links. All were reachable on 2026-11-29 except three that block scripts (W3C, Harvard Stat 110, Tableau training); check those in a browser. Confirm each is free, in English and actually teaches the skill. Adjust `estimated_hours`.
- [ ] Check each role's skill list and required / preferred / bonus levels (`roles.json`).
- [ ] Check the prerequisite links (`prerequisites.json`): too many make learning plans long.
- [ ] Confirm the grouping decisions and the case-sensitive names (Go, C, R, Swift). Since Phase E7 an alias may only be another spelling or a member of a family (pinecone → Vector Databases, jira → Project Management, GitHub → Git); a *different* tool must not be an alias of another tool, because the app would show a skill the resume never names. 15 tools were split into their own skills (Vite, Vitest, Cypress, Selenium, Keras, Seaborn, NLTK, LlamaIndex, Grafana, RabbitMQ, Netlify, Heroku, MariaDB, Adobe XD, LightGBM) and 15 such aliases were dropped (rollup, testing library, catboost, wandb, datadog, pulumi, cloudformation, nosql, state management…); see REVIEW.md "Phase E7".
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
| `ALPHA` | 0.6 | used since Phase E2 with the **sample** job posts (65 to 125 per role) | Re-check once a real dataset replaces the sample data |
| `PRIORITY_HIGH` | > 0.6 (strict since Phase E3) | a missing nice-to-have scores exactly 0.6 and was shown as high | Do users agree with which gaps are "high"? |
| `REC_WEIGHTS` | 0.40 / 0.30 / 0.20 / 0.10 | plan values; with the sample data job demand gives 9.7 to 20 points (65 to 125 posts per career; invented numbers) | Re-check with real data; do users agree with the top 3? |
| `REC_SIM_LOW` / `REC_SIM_HIGH` | 0.10 / 0.70 | 7 hand-made profiles each rank their own career first | Check on real (consented) profiles |
| `MIN_ROLE_POSTS` | 30 | sample data has 65 to 125 posts per role | With real data: is 30 enough for stable frequencies? |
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

- **The job-post data is SYNTHETIC sample data** (`data/jobs/sample_job_posts.json`, 984 posts written by `scripts/make_sample_job_posts.py`, made-up companies). Skill-gap priorities and "what employers are asking for" use it, and the app labels it "sample job posts". It is **not evidence about the real job market**: say so in the report and the demo. Before the final evaluation, replace it with a real public dataset (check the licence; convert to the format in `data/jobs/README.md`; `type: "dataset"`). No code change is needed.
- The sample data gives each career a different number of posts (65 to 125, set by hand in `scripts/make_sample_job_posts.py` `POSTS_PER_ROLE`), so the job-demand factor in career recommendations can be seen working. These differences are **invented**: they show the feature, not which careers are really in demand. (Until 2026-12-03 every career had 92 posts and demand added the same points to all of them.)
- `experience_level` is stored and mentioned in the explanation but is not a scoring factor (Algorithm 5.3 has none for it).
- **The AI features need about a minute after startup** (importing PyTorch / sentence-transformers). The server itself answers in about 8 s (models load in the background, vectors are cached in `storage/cache/`); until the models are ready, resume analysis, skill gaps and learning plans answer "still starting up".
- **No database migrations** (SQLite + `create_all`). Add Alembic before switching to PostgreSQL.
- **Parsing is still rule-based.** Since 2026-12-04 headings may be numbered ("1. Skills"), spaced out ("S K I L L S"), in Urdu, or everyday names ("Toolbox", "Where I've worked", "Things I built"), and a skills list without a Skills heading is still read as one. A heading the rules don't know still puts its text in the wrong section. Education, experience and projects parsing works on common layouts; unusual layouts may miss entries (users can still add skills by hand). The edge-case set (section 6) checks skills and errors, not how education/experience entries are split.
- **Spelling check** (Phase E7, short words since 2026-12-04): one typo in words of 4+ letters (two in 9+ letters) in the Skills section is suggested for review: "Pyhton", "Javascipt", and also "Reatc", "Djano", "Flsk". Words of 4 to 5 letters must start with the same letter and not be an everyday word (`_EVERYDAY_WORDS` in `skill_dictionary.py`: "reach", "flash", "rest" are never read as skills). A typo in the first letter of a 4 to 5 letter word is not caught ("Glask" is not suggested as Flask).
- **Skills shown only through what the person did** (2026-12-04): phrases such as "made sales charts", "trained a classification model" or "led a team of 4" suggest a general skill (Data Visualization, Machine Learning, Leadership) for the user to review; 25 rules in `app/nlp/implied_skills.py` (team: review them). They never guess a specific tool (charts could be Power BI, Tableau or Excel), and phrases the rules don't cover are not found.
- **Urdu** (2026-12-04): 36 Urdu names for 23 common skills ("پائتھن" = Python, "ٹیم ورک" = Teamwork, "قیادت" = Leadership) and Urdu headings ("مہارتیں", "تجربہ", "تعلیم"). **A native speaker on the team must check the spellings** (`data/seed/REVIEW.md`, "Urdu names"). Skills outside that list, and Urdu negations ("تجربہ نہیں"), are not recognised.
- **A new resume replaces the previous resume's skills** (Phase E7): skills that only came from the old resume are removed; skills the user added or renamed stay.
- **Accounts (FR-02)** use email + password. No password reset or email verification yet (needs an email service); the wrong-password limit is kept in memory, so it resets when the server restarts. **Guest accounts** ("Get started" without signing up) are never cleaned up automatically, and creating them isn't rate-limited: add a clean-up job for old guests (e.g. no login for 30 days) and a limit before any public deployment.
- **Port 8001** is used for the backend on the development machine because 8000 is taken by another project.
- **Development CORS** accepts any localhost port; set `CORS_ORIGIN_REGEX` empty for production.

## 6. Edge-case resume set (Phase E7, 2026-12-03)

13 made-up resumes in `skillforge-backend/tests/fixtures/edge_resumes/` (generated by `scripts/make_edge_resumes.py`). Their expected results (`expected.json`) were written **before** the analyzer was run on them. Run `scripts/check_edge_resumes.py` against a running backend to print this table again; `tests/test_edge_resumes.py` runs the same checks in pytest.

**First run (before the Phase E7 fixes): 11 of 13.** Two real failures:
- `misspellings.pdf`: "Javascipt" was suggested as **Java** (closer in meaning than in spelling). Fixed: a spelling check suggests the skill one typo away ("Did you mean JavaScript?"), still for the user to confirm.
- `grouped_tools.pdf`: Vite, Keras, Cypress and Grafana were shown as Webpack, TensorFlow, Playwright and Prometheus. Fixed: those tools are now their own skills; the skill gap shows them as "partly there" (Webpack ← Vite 0.68, Playwright ← Cypress 0.66, PyTorch ← Keras 0.66).

Also fixed in Phase E7 (not a file case, covered by `test_new_resume_replaces_old_resume_skills`): uploading a new resume used to keep skills that only the old resume had.

**After the fixes: 13 of 13** (live server, 2026-12-03):

| File | What it tests | Result | Notes | Skills found |
|---|---|---|---|---|
| two_column.pdf | Two-column layout: skills on the left, experience on the right (lines side by side in the PDF) | Pass | OK (0.6 s) | Docker, FastAPI, Git, PostgreSQL, Python, REST APIs |
| skills_table.docx | Skills written in a three-column Word table | Pass | OK (0.4 s) | Django, Flask, Git, Linux, PostgreSQL, Redis |
| unusual_headings.pdf | Unusual headings: Toolbox, Where I've worked, Things I built | Pass | OK (0.3 s) | AWS, Ansible, Kubernetes, Terraform |
| no_headings.pdf | No headings at all, only paragraphs | Pass | OK (0.3 s) | JavaScript, MongoDB, Node.js, React, TypeScript |
| very_short.pdf | Very short: one line with a name and a job title | Pass | 422: We could only read a few words from this file, so we can't analyse it. If it is a scanned document, upload a text-based PDF or Word file. You can also add your skills by hand on the Skills page. |  |
| six_pages.pdf | Six pages long; skills on the first, fourth and last page; must finish within 30 s (NFR-P03) | Pass | OK (0.5 s) | Android Development, Kotlin, Python, Rust |
| image_only.pdf | Image only: shapes, no text layer (like a scan) | Pass | 422: We could only read a few words from this file, so we can't analyse it. If it is a scanned document, upload a text-based PDF or Word file. You can also add your skills by hand on the Skills page. |  |
| misspellings.pdf | Misspelled skills: Pyhton, ReactJS, Javascipt, Postgress, Dokcer | Pass | OK (0.3 s) | Docker (to review), JavaScript (to review), PostgreSQL, Python (to review), React |
| negations.pdf | Negations: no experience with Java, currently learning Docker, would like to learn Kubernetes | Pass | OK (0.2 s) | Git, Python, SQL, Statistics |
| everyday_words.pdf | Everyday words that are also skill names: go, R&D, swift, spring, rest | Pass | OK (0.3 s) | Communication, Excel |
| non_tech.pdf | Non-technical resume (accountant) | Pass | OK (0.4 s) | Communication, Excel |
| mixed_urdu.docx | Mixed English and Urdu text | Pass | OK (0.3 s) | Django, Python, SQL |
| grouped_tools.pdf | Tools that used to be grouped under another tool: Vite, Keras, Cypress, Grafana | Pass | OK (0.4 s) | Cypress, Grafana, Keras, Vite |

**Re-run after the four limit fixes (2026-12-04): 13 of 13** (live server). The first re-run found one new problem:
the table resume's column header "Area" was suggested as Web Accessibility (one letter from its alias "aria"). Fixed:
short typos are only matched to skill names of 5 or more letters. New suggestions from phrases, all fair readings and
all left for the user to review: Technical Writing ("Wrote clear documentation", a filler line in several files) and
REST APIs ("Built and maintained 12 API endpoints"). The typo and skill-count checks now judge only skills found by
name; phrase suggestions have their own tests (`tests/test_resume_limits.py`).
