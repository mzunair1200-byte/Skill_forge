# SkillForge AI frontend: changes made

## Bug fixes

1. **No silent fallback to sample data in live mode.** Every API call in `skillforgeApi.ts` used to return mock data when the backend failed. Now the error is shown on the page, with a clear message when the server can't be reached.
2. **Changing role no longer shows the old role's results.** Selecting a new role clears the previous skill-gap report and learning path, and the Skill Gap, Learning Path and Dashboard pages reload for the new role. Out-of-order responses are ignored, so quickly switching roles can't show the wrong report.
3. **Skill edits are saved.** Adding, confirming, editing or removing a skill now calls `PUT /profiles/{id}/skills`. It also clears the gap report, learning path and recommendations, since those were computed from the old skills. Duplicate skills can't be added.
4. **The Dashboard shows real values.** The hard-coded placeholders are gone (ATS score 82, 67 % match, 6/2/4 skills, 10 weeks). Missing data shows "—" with a hint, and the Dashboard loads the gap report and recommendations itself. A saved resume analysis is also loaded at startup.
5. **The default role comes from the backend's role list.** The app prefers the role matching the career goal, then `role_fullstack_ai` if it exists, then the first role. It no longer sends a role id the backend may not have.
6. **The Mock/Live switch reloads the app.** Mock and live mode keep separate profile ids. A profile the backend no longer has (404) is recreated automatically.

Related fixes found while doing the above:

- Pages opened directly by URL (e.g. `#recommendations`, `#portfolio`, `#gaps`) used to stay empty, because they tried to load before the profile existed. They now load once it's ready.
- The Profile form opened by URL started empty, so saving it could wipe the stored profile. It now fills in once the profile loads, and save errors show on the page instead of in a browser `alert`.
- Spinners are now tracked per request, so one request finishing can't hide another's spinner.
- "Reset session" still clears the session if the server-side delete fails.
- The session token now uses `crypto.randomUUID()` instead of `Math.random()`.

## Cleanup

- Removed the unused Vite template files (`App.css`, `hero.png`, `react.svg`, `vite.svg`, `icons.svg`) and all unused imports and variables. The `noUnusedLocals` and `noUnusedParameters` checks are now on, so these get caught at build time. Lint is clean.
- Replaced the template README with real setup, configuration and API docs.
- Plotly is now an npm dependency instead of a CDN script, so charts work without internet. It loads lazily on first use, and the chart text colour follows the theme.
- Dark mode is remembered between visits, and the hard-coded white panels now follow the theme.
- Clickable cards (Dashboard stats, landing modules, sidebar logo, ATS criteria) work with the keyboard (Enter/Space) and show a focus ring.
- The loading spinner no longer shows resume-parsing steps on every page; only the resume analysis shows them. Its colour now matches the teal theme, and screen readers announce it.

## Not changed (your call)

- Spec references in UI text (e.g. "FR-73", "Table 5.16 Rule 1 Violation"). These are useful for examiners but confusing for real users.
- The client-side algorithm previews (sliders and "simulate cycle"). They're now listed as simulations in the README.
