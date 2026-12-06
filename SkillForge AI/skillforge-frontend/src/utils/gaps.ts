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
