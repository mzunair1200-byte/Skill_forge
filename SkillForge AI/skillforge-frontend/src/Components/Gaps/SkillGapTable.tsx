import React, { useMemo, useState } from 'react';
import { SkillGapItem, SkillGapStatus } from '../../API_Client/types';
import { Badge, Card, SectionTitle } from '../UI/primitives';
import { cx } from '../../utils/ui';
import { staggerStyle } from '../../utils/motion';
import { GAP_STATUS, PRIORITY, pct } from '../../utils/labels';

interface SkillGapTableProps {
  items: SkillGapItem[];
  /** The posting frequencies come from sample (synthetic) job data: say so. */
  sampleData?: boolean;
  /** The report is for a job post the user pasted, not a career. */
  fromJobPost?: boolean;
  className?: string;
}

type Filter = SkillGapStatus | 'all';

const FILTERS: Array<{ id: Filter; label: string }> = [
  { id: 'all', label: 'All' },
  { id: 'missing', label: 'Missing' },
  { id: 'partial', label: 'Partly there' },
  { id: 'matched', label: 'You have it' },
];

const STATUS_ORDER: Record<SkillGapStatus, number> = { missing: 0, partial: 1, matched: 2 };

const LEVEL: Record<string, string> = { required: 'Required', preferred: 'Nice to have', bonus: 'Bonus', high: 'Required', medium: 'Nice to have', low: 'Bonus' };

/**
 * Why this skill is on the list, in real numbers: "Required · in 62% of sample job posts".
 * (The career's name is in the card above, so it isn't repeated on every row.)
 */
function whyLine(item: SkillGapItem, fromJobPost: boolean, sampleData: boolean): string {
  const level = LEVEL[item.importance] ?? 'Required';
  if (fromJobPost) return `${level} in this job post`;
  return item.posting_frequency !== undefined
    ? `${level} · in ${pct(item.posting_frequency)}% of ${sampleData ? 'sample ' : ''}job posts`
    : `${level} for this career`;
}

/** Required skills for the role, most important gaps first. */
export const SkillGapTable: React.FC<SkillGapTableProps> = ({ items, sampleData = false, fromJobPost = false, className = '' }) => {
  const [filter, setFilter] = useState<Filter>('all');

  const counts = useMemo(() => {
    const c: Record<Filter, number> = { all: items.length, missing: 0, partial: 0, matched: 0 };
    items.forEach((i) => (c[i.status] += 1));
    return c;
  }, [items]);

  const rows = useMemo(
    () =>
      items
        .filter((i) => filter === 'all' || i.status === filter)
        .sort((a, b) => STATUS_ORDER[a.status] - STATUS_ORDER[b.status] || b.priority_score - a.priority_score),
    [items, filter]
  );

  return (
    <Card className={cx('p-0 sm:p-0', className)}>
      <div className="p-5 pb-0 sm:p-6 sm:pb-0">
        <SectionTitle
          title={fromJobPost ? 'Skills this job asks for' : 'Skills this career needs'}
          description={
            fromJobPost
              ? 'Gaps are ordered by whether the job post requires the skill or only lists it as nice to have.'
              : 'Gaps are ordered by how important the skill is for the role and how often employers ask for it.'
          }
        />
        <div role="group" aria-label="Filter skills" className="flex flex-wrap gap-1.5">
          {FILTERS.map((f) => (
            <button
              key={f.id}
              type="button"
              aria-pressed={filter === f.id}
              onClick={() => setFilter(f.id)}
              className={cx(
                'h-9 rounded-full px-3.5 text-sm font-medium transition-colors',
                filter === f.id ? 'bg-primary text-primary-fg' : 'border border-line text-fg-muted hover:bg-subtle'
              )}
            >
              {f.label} <span className="opacity-70">{counts[f.id]}</span>
            </button>
          ))}
        </div>
      </div>

      <div className="mt-4 overflow-x-auto">
        <table className="w-full min-w-[620px] text-left text-sm">
          <thead>
            <tr className="border-y border-line bg-soft text-[13px] text-fg-muted">
              <th scope="col" className="px-5 py-3 font-medium sm:px-6">Skill</th>
              <th scope="col" className="px-3 py-3 font-medium">Status</th>
              <th scope="col" className="px-3 py-3 font-medium">Details</th>
              <th scope="col" className="px-5 py-3 text-right font-medium sm:px-6">Priority</th>
            </tr>
          </thead>
          <tbody key={filter} className="sf-stagger">
            {rows.map((item, i) => (
              <tr key={item.item_id} style={staggerStyle(i)} className="border-b border-line last:border-b-0">
                <th scope="row" className="px-5 py-3.5 align-top sm:px-6">
                  <span className="block font-semibold">{item.skill_name}</span>
                  <span className="mt-0.5 block text-[13px] font-normal text-fg-subtle">{whyLine(item, fromJobPost, sampleData)}</span>
                </th>
                <td className="px-3 py-3.5">
                  <Badge tone={GAP_STATUS[item.status].tone}>{GAP_STATUS[item.status].label}</Badge>
                </td>
                <td className="px-3 py-3.5 text-fg-muted">
                  {item.status === 'partial' && item.matched_with_skill
                    ? `Close to your ${item.matched_with_skill} (${pct(item.similarity)}% similar)`
                    : item.status === 'matched'
                    ? item.matched_with_skill && item.matched_with_skill !== item.skill_name
                      ? `Covered by ${item.matched_with_skill}`
                      : 'On your profile'
                    : 'Not on your profile yet'}
                </td>
                <td className="px-5 py-3.5 text-right sm:px-6">
                  {item.status === 'matched' ? (
                    <span className="text-fg-subtle">Not needed</span>
                  ) : (
                    <Badge tone={PRIORITY[item.priority].tone}>{PRIORITY[item.priority].label}</Badge>
                  )}
                </td>
              </tr>
            ))}
            {rows.length === 0 && (
              <tr>
                <td colSpan={4} className="px-6 py-8 text-center text-fg-muted">No skills in this group.</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </Card>
  );
};

export default SkillGapTable;
