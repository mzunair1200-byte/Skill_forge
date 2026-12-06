import type { PageId } from '../Components/Layout/AppShell';
import type { useProfile } from '../context/ProfileContext';

/**
 * The seven steps of the journey, in the system flow order:
 * Resume → Skills → Skill gaps → Career → Learning → Portfolio → Job market.
 * Each step opens one page; a step counts as done when the result it produces exists.
 * Steps marked `soon` belong to modules of the next project phase (plan Phase E5): they stay
 * visible as "Coming soon" but don't count towards progress.
 */
export interface JourneyStep {
  number: number;
  page: PageId;
  title: string;
  /** Call to action shown when this is the next step. */
  action: string;
  /** One-line explanation of why the step matters. */
  why: string;
  /** Built in the next phase: shown as "Coming soon", not counted. */
  soon?: boolean;
}

export const JOURNEY_STEPS: JourneyStep[] = [
  {
    number: 1,
    page: 'resume',
    title: 'Resume',
    action: 'Upload your resume',
    why: 'We read your resume, score it and pull out your skills.',
  },
  {
    number: 2,
    page: 'profile',
    title: 'Skills',
    action: 'Review your skills',
    why: 'Confirm the skills we found, add anything we missed, and tell us your career goal.',
  },
  {
    number: 3,
    page: 'gaps',
    title: 'Skill gaps',
    action: 'See your skill gaps',
    why: 'Check your skills against sample job posts or your career goal, and see what you still need.',
  },
  {
    number: 4,
    page: 'recommendations',
    title: 'Career',
    action: 'Choose your career',
    why: 'Compare careers that fit your skills and interests, then pick the one to aim for.',
  },
  {
    number: 5,
    page: 'learning',
    title: 'Learning',
    action: 'Get your learning plan',
    why: 'A step-by-step plan for the skills your chosen career needs, basics first.',
  },
  {
    number: 6,
    page: 'portfolio',
    title: 'Portfolio',
    action: 'Get portfolio tips',
    why: 'Learn how to present your projects and skills to employers.',
    soon: true,
  },
  {
    number: 7,
    page: 'market',
    title: 'Job market',
    action: 'Explore the job market',
    why: 'See which roles and skills employers are hiring for right now.',
    soon: true,
  },
];

/** Steps that can be done now. */
export const AVAILABLE_STEPS = JOURNEY_STEPS.filter((s) => !s.soon);

export const TOTAL_STEPS = AVAILABLE_STEPS.length;

/** True for pages of modules that come in the next phase (they show a "Coming in the next phase" screen). */
export function isNextPhase(page: PageId): boolean {
  return JOURNEY_STEPS.some((s) => s.page === page && s.soon);
}

type ProfileState = ReturnType<typeof useProfile>;

/** Which available journey steps are finished, based on the current session data. */
export function completedSteps(state: ProfileState): Set<number> {
  const done = new Set<number>();
  if (state.atsResult) done.add(1);
  if (state.skills.length > 0 && state.skills.every((s) => s.confirmed_by_user)) done.add(2);
  if (state.skillGapReport) done.add(3);
  if (state.roleChosen) done.add(4);
  if (state.learningPath && state.learningPath.role_id === state.selectedRoleId) done.add(5);
  if (state.portfolioGuidance) done.add(6);
  if (state.marketVisited) done.add(7);
  for (const s of JOURNEY_STEPS) if (s.soon) done.delete(s.number);
  return done;
}

/** The first unfinished available step, or null when everything is done. */
export function nextStep(done: Set<number>): JourneyStep | null {
  return AVAILABLE_STEPS.find((s) => !done.has(s.number)) ?? null;
}

/** The journey step a page belongs to. */
export function stepForPage(page: PageId): JourneyStep | undefined {
  return JOURNEY_STEPS.find((s) => s.page === page);
}

/** "Step N of 5" label for a page header ("Coming in the next phase" for later modules). */
export function stepLabel(page: PageId): string | undefined {
  const step = stepForPage(page);
  if (!step) return undefined;
  return step.soon ? 'Coming in the next phase' : `Step ${step.number} of ${TOTAL_STEPS}`;
}
