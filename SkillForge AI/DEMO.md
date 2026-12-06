# SkillForge AI: demo script for the internal evaluation

About 12 minutes. Phase 1 modules: **Resume Analyzer, Skill Gap Analyzer, Career Recommendation Engine**, plus the
Learning Path Generator as a bonus. Portfolio Advisor and Job Market are shown only as "Coming in the next phase".

## Before the demo (15 minutes before)

1. Start the backend (in `SkillForge AI\skillforge-backend`):
   `.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8001`
   Wait about a minute, then open http://127.0.0.1:8001/api/health: it must say `"models_status": "ready"`.
   (Before that, resume analysis, skill gaps and careers answer "still starting up".)
2. Start the frontend (in `SkillForge AI\skillforge-frontend`): `npm run dev`, then open http://localhost:5173.
3. In the sidebar, **Example data must be off** (otherwise everything is sample data).
4. Use a fresh browser window (or log out) so you start as a new guest.
5. Have these files ready on the desktop:
   - `skillforge-backend\tests\fixtures\resumes\strong.pdf` (main demo; fictional student "Ayesha Rahman")
   - `skillforge-backend\tests\fixtures\edge_resumes\negations.pdf` and `misspellings.pdf` (for questions)
   - the job post text in section 4 below
6. Optional: try the whole flow once, then click **Delete my account** on the Account page to start clean.

## 1. Landing page (30 s)

Show the hero and "How it works". Click **Get started**: the app opens straight away as a guest (no sign-up form).

## 2. Resume Analyzer (3 min)

1. Resume page → upload `strong.pdf` → **Analyse resume**.
2. The **agents** view: each line is a real step of the analysis with its real numbers (pages and words read,
   sections found, possible skills, skills matched, score, entries saved) and how long it took. Say: "This is a
   playback of what the server really did; it isn't a fake progress bar. You can skip it."
3. **Resume score** (100 for this resume): five criteria, each with plain-language checks and suggestions.
4. **Which career are you aiming for?** Choose **Full-Stack AI Engineer**. The skill gaps and learning plan follow this.
5. **Your skills**: 26 skills. Point out that every skill comes from the resume text, for example "Vue composition API" → Vue.js,
   and "Neural nets" → Deep Learning (matched by meaning).
6. (If asked about honesty) upload `negations.pdf`: "no experience with Java", "currently learning Docker" and
   "would like to learn Kubernetes" are **not** added. `misspellings.pdf`: "Pyhton" and "Javascipt" are not added
   silently; they wait for review as "Did you mean Python?".

## 3. Skills page (1 min)

Show the career goal list, experience level, preferred industry and interests. Add the interests
"AI products" and "web apps" and save (the careers will now also use interests).

## 4. Skill Gap Analyzer (3 min)

1. **Job posts** (opens first): a job board of sample posts (made-up companies, labelled "Sample post"). Each card says
   "You have N of M skills" and shows the missing skills first. Search "power bi", filter by career or city, sort by
   best match or newest. Click a post: one plain sentence ("You have 4 of 5 required skills. The main gap is
   Statistics."), the skill table, and the full post beside it. "Back to job posts" keeps the filters.
2. **A career** (Full-Stack AI Engineer): match card (about 57%: have / partly there / missing), the line
   "Priorities also use 105 sample job posts…", the table with a **why line** per skill ("Required · in 88% of sample
   job posts"), the skills-by-area chart, and "What employers are asking for".
3. **Paste a job post**, title "Junior Data Analyst", text:

   ```
   We are a retail company in Karachi looking for a junior analyst.

   Requirements:
   - Strong SQL and Excel
   - Experience building dashboards in Power BI or Tableau
   - Basic statistics

   Nice to have:
   - Python (pandas)
   - Experience with A/B testing
   ```
   The report separates required and nice-to-have skills from the post itself.

## 5. Career Recommendation Engine (2 min)

1. Careers page: all 10 careers ranked. Open **How the X% adds up** on the first card (Full-Stack AI Engineer, about 84%): points from skills you have,
   similar background, job demand and interests. A factor without data says "Not used" and why.
2. **What matters to you**: move the sliders; the order changes on the page only.
3. **Choose this career** → goes to the learning plan.

## 6. Learning plan (1 min, bonus module)

Ordered steps (basics first, "Needed before …" for added foundations), weeks per step, and free resources picked
from our own checked list (no made-up links).

## 7. Close (30 s)

My journey: "You've completed every step" with all five bars filled. Portfolio and Job market say "Coming in the next phase".

## Honest answers to likely questions

**Where does the job data come from?**
It is **synthetic sample data**: 984 job posts written by a script for this project (`data/jobs/sample_job_posts.json`,
made-up companies, Pakistani cities, 12 months). The app always calls it "sample job posts". It is not evidence about
the real job market. The format is source-neutral (FR-60), so a real public dataset can replace it before the final
evaluation by changing data, not code. No scraped data and no other people's API keys were used.

**Where is the AI?**
- **Sentence embeddings** (all-MiniLM-L6-v2, Sentence Transformers) compare meaning: mapping resume terms that aren't
  in our list to skills ("Neural nets" → Deep Learning), "partly there" matches in the skill gap (Vite ↔ Webpack),
  profile-to-career similarity and interests in recommendations, and resource relevance in the learning plan.
- **spaCy** tokenises the text for the phrase matcher that finds the 171 skills and 477 alternative names, with a
  negation check ("no experience with").
- The scoring follows the SRDS algorithms: skill gap (Alg. 5.2), career recommendation with four weighted factors
  rescaled when one is missing (Alg. 5.3), resource relevance (Alg. 5.4) and prerequisite ordering (Alg. 5.5).
- **There is no large language model in this phase.** Explanations are built from the real numbers, so they can't
  invent anything. An LLM is planned later only for portfolio text and a second check on unsure skills, with a
  fallback when it isn't available.

**How do you know the extraction works?**
Automated tests (backend pytest) plus 13 edge-case resumes whose expected results were written before running them:
two columns, a skills table, odd or no headings, very short, six pages, image only, misspellings, negations, everyday
words like "go" and "swift", non-technical, mixed English and Urdu. The first run found two real problems (a typo
suggested as the wrong skill, and some tools shown as a different tool); both were fixed and now all 13 pass
(HANDOFF.md section 6). Formal precision/recall (ER-08) on labelled real resumes is still to do.

**What happens to my resume?**
The file and its raw text are deleted right after the analysis; only the score, skills and parsed entries are kept.
"Delete my data" and "Delete my account" are on the Account page.

**Why does job demand differ between careers?**
The sample data gives each career a different number of posts (65 to 125), so the demand factor adds more points to
careers with more posts (Backend Engineer has the most). These numbers were set by hand to show the feature working;
they are not real market shares, and the page says the posts are sample data. A real dataset would replace them.

**Known limits** (see HANDOFF.md section 5): rule-based section parsing, only a short list of Urdu skill names,
skills implied by phrases the rules don't cover aren't found, the seed data still needs the team's review (REVIEW.md), no password reset yet.
