# SkillForge AI

A career-intelligence web app (COMSATS University Islamabad, Wah Campus — Final Year Project). Students and fresh graduates upload a resume, get an ATS-style score with suggestions, see which skills they're missing for a career, and get an ordered learning plan with free resources.

| Folder | What |
|---|---|
| `SkillForge AI/skillforge-frontend/` | React 19 + TypeScript + Vite + Tailwind frontend (all six modules; guided 7-step journey) |
| `SkillForge AI/skillforge-backend/` | FastAPI backend: Resume Analyzer, Skill Gap Analyzer, Learning Path Generator (spaCy + Sentence Transformers) |
| `SkillForge AI/plan.md` | Backend build plan, phase checklists and progress log |
| `SkillForge AI/HANDOFF.md` | What the team still needs to review, tune and evaluate |
| `CLAUDE.md` | Detailed project map (kept up to date after every change) |

## Quick start

1. **Backend** — follow `SkillForge AI/skillforge-backend/README.md` (setup, seed, run on port 8001).
2. **Frontend** — in `SkillForge AI/skillforge-frontend`: `copy .env.example .env`, `npm install`, `npm run dev`, open the printed address.

Without the backend, switch on **Example data** in the app's header to explore every page with built-in sample data.

## Status

| Module | State |
|---|---|
| Resume Analyzer | Live (backend) |
| Skill Gap Analyzer | Live (backend) |
| Personalized Learning Path Generator | Live (backend) |
| Career Recommendation Engine | Live (backend); job demand uses sample (synthetic) job posts |
| AI Portfolio Advisor | Next phase: the app shows a "Coming in the next phase" screen |
| Job Market Analytics Dashboard | Next phase: the app shows a "Coming in the next phase" screen |
