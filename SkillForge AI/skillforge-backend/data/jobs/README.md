# Job-post data

## `sample_job_posts.json`: SYNTHETIC sample data

**These are not real job adverts.** The 2,410 posts were written by a script for testing SkillForge
(`scripts/make_sample_job_posts.py`, fixed random seed, so it gives the same file every time). The companies are
made up. The numbers they produce (how often a skill is asked for, trends) are **not evidence about the real job
market**. The app, the README and the report must always call them **sample job data**.

How the posts were made:

- 29 role families (every SkillForge career, plan Phase F3c), 60 to 130 posts each (different on purpose so job demand differs between careers; the numbers are invented, not real market shares), plus
  35 posts for titles SkillForge doesn't cover (they stay unmapped) and re-posted duplicates (~2%, the loader removes them).
- Posts read like real adverts (Phase F3c): company line, about the role, what you will do, requirements with an
  experience line and a degree line, nice to have, work setup (on-site, hybrid or remote), benefits, how to apply.
  Levels: about 10% internships, 35% junior / associate, 35% mid, 20% senior. Each post's `experience` field matches
  its level, and posts for fresh graduates and interns never ask for "N+ years". Only English spellings of skills are used.
- Each role family has a list of skills with the chance that a post mentions it; some chances change over the
  12 months (for example Model Context Protocol and Retrieval-Augmented Generation rise, jQuery and Hadoop fall),
  so frequencies and trends are not flat. Titles that name a skill always ask for it ("Flutter Developer").
- Skills are written with their dictionary name or an alias ("Postgres", "K8S"), as real posts do.
- Posting dates: 2025-12-01 to 2026-11-30. Locations: Islamabad, Rawalpindi, Lahore, Karachi, Peshawar,
  Faisalabad, Multan, Hyderabad, Remote.

## Format (source-neutral)

```json
{"source": {"source_id": "...", "name": "...", "type": "synthetic | dataset | api | manual",
            "licence_note": "...", "collected_at": "YYYY-MM-DD"},
 "posts": [{"external_id": "...", "title": "...", "company": "...", "location": "...",
            "posted_at": "YYYY-MM-DD", "description": "...",
            "experience": "1 to 3 years"}]}   // experience is optional (Phase F3c)
```

To use a **real public dataset** later: check its licence, convert it to this format with `type: "dataset"` and a
licence note, then run `scripts/load_job_posts.py --file <file>`. No code change is needed. Never use leaked data
or other people's API keys.

## `role_title_rules.json`

Maps a post title to a SkillForge role (first matching pattern wins). Posts whose role is not in the database yet
are stored without a role and reported as "waiting for a role". Specific careers come before broader ones
(DevSecOps before security and DevOps, MLOps before machine learning, BI before data analyst, Android and iOS before
mobile). After new roles are added, run
`scripts/load_job_posts.py --remap`.

## Loading

```powershell
.\.venv\Scripts\python.exe scripts\load_job_posts.py
```

Prints a data-quality summary: records read, duplicates removed, posts per role, unmapped posts, posts with no
skills, skills per post. A role's skill frequencies are used by the Skill Gap Analyzer only when the role has at
least `MIN_ROLE_POSTS` (30) posts.
