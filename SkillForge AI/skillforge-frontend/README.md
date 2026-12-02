# SkillForge AI — Frontend

React + TypeScript + Vite frontend for **SkillForge AI**, a career intelligence platform (COMSATS FYP). It covers six modules:

| Module | Page |
| --- | --- |
| Resume ATS Analyzer (UC-02, UC-03) | `#resume` |
| Skill Gap Analyzer (UC-05) | `#gaps` |
| Career Recommendations (UC-06) | `#recommendations` |
| Personalized Learning Path (UC-07) | `#learning` |
| AI Portfolio Advisor (UC-08) | `#portfolio` |
| Job Market Analytics (UC-09, UC-10) | `#market` |

Plus a landing page, an integrated dashboard (`#dashboard`) and a profile/skills page (`#profile`).

## Requirements

- Node.js **20.19+** or **22.12+** (required by Vite 8)
- The SkillForge FastAPI backend, for live mode (not included in this folder)

## Getting started

```bash
npm install
npm run dev        # http://localhost:5173
```

Other scripts:

```bash
npm run build      # type-check + production build into dist/
npm run preview    # serve the production build
npm run lint       # oxlint
```

## Configuration (`.env`)

| Variable | Default | Meaning |
| --- | --- | --- |
| `VITE_API_BASE_URL` | `http://127.0.0.1:8001/api` | Base URL of the FastAPI backend (use 127.0.0.1, not localhost: on Windows localhost tries IPv6 first and adds up to ~2 s per request) |
| `VITE_USE_MOCK` | `true` | Start in mock mode (built-in sample data, no backend needed) |
| `VITE_APP_NAME` / `VITE_APP_VERSION` | | Display values |

### Mock mode vs live mode

The switch in the top bar flips between the two and reloads the app. The choice is remembered in the browser.

- **Mock mode** uses the sample data in `src/API_Client/mockData.ts`, with short delays to imitate processing time.
- **Live mode** calls the backend. **If a request fails, the page shows an error. It never falls back to sample data,** so whatever you see in live mode really came from the backend.

Each mode keeps its own profile id in `localStorage`, so a mock profile is never sent to the real backend. If the backend no longer knows the saved profile (HTTP 404), a new one is created automatically.

## Backend API expected

Opening the app without a login creates a guest account (`/auth/guest`); users can sign up later (`/auth/upgrade`, keeps their data) or log in (`/auth/login`). Every other request sends the login token as `Authorization: Bearer <token>`. Error responses should use FastAPI's `{"detail": "..."}` shape.

| Method | Path | Body |
| --- | --- | --- |
| POST | `/profiles` | partial profile (optional) |
| GET / PUT / DELETE | `/profiles/{id}` | PUT: partial profile |
| POST | `/profiles/{id}/resume` | multipart, field `file` (PDF/DOCX, ≤ 5 MB) |
| POST / GET | `/profiles/{id}/resume/analysis` | — (GET returns 404 if no resume yet) |
| GET / PUT | `/profiles/{id}/skills` | PUT: `{ "skills": ProfileSkill[] }` |
| GET | `/roles` | — |
| POST | `/profiles/{id}/skill-gap` | `{ "role_id": "..." }` |
| POST | `/profiles/{id}/recommendations` | — |
| POST | `/profiles/{id}/learning-path` | `{ "role_id": "..." }` |
| POST | `/profiles/{id}/portfolio-guidance` | `{ "career_goal": "..." }` |
| GET | `/market/overview?category=` | — |
| GET | `/market/trends?role_id=` | — |
| GET | `/market/locations` | — |

Response shapes are defined in `src/API_Client/types.ts` (they follow SRDS Tables 5.5–5.9).

## Project structure

```
src/
  API_Client/   axios client, API functions, types, mock data
  context/      ProfileContext: shared session state and actions
  Pages/        one component per screen
  Components/   reusable UI (layout, gaps table, cards, spinners…)
  Charts/       Plotly wrapper (Plotly is bundled, so charts work offline)
  utils/        small helpers
```

## Notes on simulated controls

Some controls are **client-side previews** for demonstrating the algorithms. They don't call the backend:

- Learning Path: the relevance-threshold and weight sliders, "simulate cycle", and the graph view's grouping
- Skill Gap: α and T_partial sliders (status and priority are recalculated in the browser)
- Recommendations: weight sliders and factor switches (re-ranking happens in the browser)
