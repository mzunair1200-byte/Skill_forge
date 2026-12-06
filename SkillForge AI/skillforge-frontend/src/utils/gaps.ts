import type { SkillGapReport } from '../API_Client/types';

/** "A", "A and B", "A, B and C". */
export function joinNames(names: string[]): string {
  if (names.length <= 1) return names[0] ?? '';
  return `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]}`;
}

/**
 * One plain sentence about a gap report (plan Phase F2), e.g.
 * "You have 6 of 9 required skills. The main gaps are Power BI and Statistics."
 * Counts the required skills when the report has any (nice-to-haves are mentioned separately), otherwise every skill.
 */
export function gapSummaryText(report: SkillGapReport): string {
  const required = report.items.filter((i) => i.importance === 'required');
  const counted = required.length ? required : report.items;
  const kind = required.length ? 'required skills' : 'skills';
  if (counted.length === 0) return 'This has no skills we could compare with yours.';

  const have = counted.filter((i) => i.status === 'matched').length;
  const partly = counted.filter((i) => i.status === 'partial').length;
  const gaps = counted
    .filter((i) => i.status !== 'matched')
    .sort((a, b) => b.priority_score - a.priority_score)
    .slice(0, 3)
    .map((i) => i.skill_name);
  const extras = required.length ? report.items.filter((i) => i.importance !== 'required' && i.status !== 'matched').length : 0;

  const first =
    have === counted.length
      ? counted.length === 1
        ? `You have the one ${kind.replace('skills', 'skill')} it asks for.`
        : `You have ${counted.length === 2 ? 'both' : `all ${counted.length}`} ${kind}.`
      : `You have ${have} of ${counted.length} ${kind}${partly ? `, and ${partly} more partly` : ''}.`;
  const second = gaps.length ? ` The main ${gaps.length === 1 ? 'gap is' : 'gaps are'} ${joinNames(gaps)}.` : '';
  const third = extras ? ` ${extras} nice-to-have ${extras === 1 ? 'skill is' : 'skills are'} still open.` : '';
  return first + second + third;
}

/** "2026-11-28" -> "28 Nov 2026". */
export function formatPostDate(day: string): string {
  const d = new Date(`${day}T00:00:00`);
  return Number.isNaN(d.getTime()) ? day : d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
}

/** "Today", "Yesterday", "3 days ago", "2 weeks ago", "4 months ago" (job cards, Phase F5). */
export function postedAgo(day: string, now: Date = new Date()): string {
  const d = new Date(`${day}T00:00:00`);
  if (Number.isNaN(d.getTime())) return day;
  const days = Math.max(0, Math.floor((now.getTime() - d.getTime()) / 86400000));
  if (days === 0) return 'Today';
  if (days === 1) return 'Yesterday';
  if (days < 7) return `${days} days ago`;
  if (days < 30) return `${Math.floor(days / 7)} ${days < 14 ? 'week' : 'weeks'} ago`;
  if (days < 365) return `${Math.floor(days / 30)} ${days < 60 ? 'month' : 'months'} ago`;
  return 'Over a year ago';
}

/** "Brightmoss Systems" -> "BS" for the logo tile. */
export function companyInitials(name: string): string {
  const words = name.split(/\s+/).filter(Boolean);
  return ((words[0]?.[0] ?? '') + (words[1]?.[0] ?? words[0]?.[1] ?? '')).toUpperCase();
}

// Soft colours for company logo tiles (a company always gets the same one).
const LOGO_TONES = [
  'bg-sky-100 text-sky-800 dark:bg-sky-950 dark:text-sky-200',
  'bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-200',
  'bg-violet-100 text-violet-800 dark:bg-violet-950 dark:text-violet-200',
  'bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-200',
  'bg-rose-100 text-rose-800 dark:bg-rose-950 dark:text-rose-200',
  'bg-teal-100 text-teal-800 dark:bg-teal-950 dark:text-teal-200',
  'bg-indigo-100 text-indigo-800 dark:bg-indigo-950 dark:text-indigo-200',
  'bg-zinc-200 text-zinc-800 dark:bg-zinc-800 dark:text-zinc-200',
];

export function logoTone(name: string): string {
  let h = 0;
  for (const ch of name) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return LOGO_TONES[h % LOGO_TONES.length];
}

/** The experience tag of a job card: "1 to 3 years", "3 to 6 months" for an internship (its type says Internship). */
export function experienceLabel(experience: string): string {
  if (experience === 'Not stated') return 'Experience not stated';
  const intern = experience.match(/^Internship \((.+)\)$/);
  if (intern) return intern[1];
  const upTo = experience.match(/^0 to (\d+) years$/); // "0 to 1 years" -> "Up to 1 year"
  return upTo ? `Up to ${upTo[1]} ${upTo[1] === '1' ? 'year' : 'years'}` : experience;
}

/** "PKR 80k to 120k a month", "Stipend PKR 20k to 30k" for internships, '' when the post gives no salary. */
export function salaryLabel(min?: number | null, max?: number | null, jobType?: string): string {
  if (!min || !max) return '';
  const k = (n: number) => (n >= 1000 ? `${Math.round(n / 1000)}k` : String(n));
  const range = `PKR ${k(min)} to ${k(max)}`;
  return jobType === 'Internship' ? `Stipend ${range}` : `${range} a month`;
}
