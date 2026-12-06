import type { BadgeTone } from '../Components/UI/primitives';
import type { SkillGapStatus, SkillPriority } from '../API_Client/types';

/** Plain-language names for skill categories. */
export const SKILL_CATEGORIES: Array<{ value: string; label: string }> = [
  { value: 'frontend', label: 'Frontend' },
  { value: 'backend', label: 'Backend' },
  { value: 'data', label: 'Data' },
  { value: 'ai_ml', label: 'AI & machine learning' },
  { value: 'cloud', label: 'Cloud' },
  { value: 'devops', label: 'DevOps' },
  { value: 'mobile', label: 'Mobile' },
  { value: 'security', label: 'Security' },
  { value: 'soft_skills', label: 'Soft skills' },
  { value: 'other', label: 'Other' },
];

export function categoryLabel(value?: string): string {
  if (!value) return 'Other';
  return SKILL_CATEGORIES.find((c) => c.value === value)?.label ?? value.replace(/_/g, ' ');
}

export const GAP_STATUS: Record<SkillGapStatus, { label: string; tone: BadgeTone }> = {
  matched: { label: 'You have it', tone: 'success' },
  partial: { label: 'Partly there', tone: 'warning' },
  missing: { label: 'Missing', tone: 'danger' },
};

export const PRIORITY: Record<SkillPriority, { label: string; tone: BadgeTone }> = {
  high: { label: 'High priority', tone: 'solid' },
  medium: { label: 'Medium priority', tone: 'outline' },
  low: { label: 'Low priority', tone: 'neutral' },
};

export const SKILL_SOURCE: Record<'resume' | 'user' | 'both', string> = {
  resume: 'From resume',
  user: 'Added by you',
  both: 'Resume + you',
};

/** Rounds a 0–1 value to a whole percentage. */
export function pct(value: number): number {
  return Math.round(value * 100);
}

/** "Jun 2024 to Aug 2024", "Jan 2025 to present" (no end = still going), "until 2021", or '' when neither is known. */
export function dateRange(start?: string | number | null, end?: string | number | null): string {
  if (!start && !end) return '';
  if (!start) return `until ${end}`;
  return `${start} to ${end || 'present'}`;
}

/** Joins the parts that exist with " · ". */
export function joinParts(...parts: Array<string | null | undefined>): string {
  return parts.filter(Boolean).join(' · ');
}
