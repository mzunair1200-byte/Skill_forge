import React from 'react';
import { ArrowRight, Check } from 'lucide-react';
import { CareerRecommendation } from '../../API_Client/types';
import { Badge, Button, Card, ProgressBar } from '../UI/primitives';
import { cx } from '../../utils/ui';

interface RoleRecommendationCardProps {
  recommendation: CareerRecommendation;
  /** True when this role is the user's current target. */
  isTarget?: boolean;
  onSelectRole: (roleId: string) => void;
  /** Opens the skill gaps for this career without choosing it. */
  onViewGaps: (roleId: string) => void;
  /** Compact version for the journey page. */
  compact?: boolean;
  className?: string;
}

const FACTORS: Array<{ key: keyof CareerRecommendation; label: string; help: string }> = [
  { key: 'skill_match_score', label: 'Skills you have', help: 'How many of the role’s key skills you already have' },
  { key: 'semantic_score', label: 'Similar background', help: 'How closely your experience matches the role description' },
  { key: 'demand_score', label: 'Job demand', help: 'How many job posts there are for this role' },
  { key: 'interest_score', label: 'Your interests', help: 'How well the role fits the interests you gave' },
];

export const RoleRecommendationCard: React.FC<RoleRecommendationCardProps> = ({
  recommendation: r,
  isTarget = false,
  onSelectRole,
  onViewGaps,
  compact = false,
  className = '',
}) => {
  if (compact) {
    return (
      <div className={cx('flex flex-col gap-2 py-3', className)}>
        <div className="flex items-baseline justify-between gap-3 text-sm">
          <span className="font-medium">{r.role_title}</span>
          <span className="font-semibold">{Math.round(r.final_score)}% fit</span>
        </div>
        <ProgressBar value={r.final_score} label={`${r.role_title} fit`} />
      </div>
    );
  }

  return (
    <Card className={cx(isTarget && 'border-2 border-primary', className)}>
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="flex items-start gap-4">
          <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-subtle text-sm font-semibold">
            {r.rank}
          </span>
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h3 className="text-lg font-semibold">{r.role_title}</h3>
              {isTarget && (
                <Badge tone="solid">
                  <Check size={12} aria-hidden="true" /> Your target
                </Badge>
              )}
            </div>
            <p className="text-sm text-fg-muted">{r.category}</p>
          </div>
        </div>
        <div className="text-right">
          <p className="text-3xl font-medium tracking-tight">{Math.round(r.final_score)}%</p>
          <p className="text-[13px] text-fg-muted">overall fit</p>
        </div>
      </div>

      <p className="mt-4 text-sm leading-relaxed text-fg-muted">{r.explanation}</p>

      <div className="mt-5 grid grid-cols-1 gap-x-8 gap-y-3 sm:grid-cols-2">
        {FACTORS.map((f) => {
          const value = r[f.key] as number | null;
          return (
            <div key={f.key} title={f.help}>
              <div className="mb-1 flex justify-between text-[13px]">
                <span className="font-medium">{f.label}</span>
                <span className="text-fg-muted">{value === null ? 'Not used' : `${Math.round(value)}%`}</span>
              </div>
              <ProgressBar value={value ?? 0} label={f.label} className={value === null ? 'opacity-40' : ''} />
            </div>
          );
        })}
      </div>

      <div className="mt-5 grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div>
          <p className="mb-2 text-[13px] font-semibold">Skills you already have</p>
          <div className="flex flex-wrap gap-1.5">
            {r.top_matching_skills.map((s) => (
              <Badge key={s} tone="success">{s}</Badge>
            ))}
          </div>
        </div>
        <div>
          <p className="mb-2 text-[13px] font-semibold">Main skills to learn</p>
          <div className="flex flex-wrap gap-1.5">
            {r.key_missing_skills.length ? (
              r.key_missing_skills.map((s) => (
                <Badge key={s} tone="danger">{s}</Badge>
              ))
            ) : (
              <span className="text-[13px] text-fg-muted">None, you’re well covered.</span>
            )}
          </div>
        </div>
      </div>

      <div className="mt-6 flex flex-wrap gap-2 border-t border-line pt-5">
        <Button onClick={() => onSelectRole(r.role_id)} variant={isTarget ? 'secondary' : 'primary'}>
          {isTarget ? 'See my learning plan' : 'Choose this career'}
          <ArrowRight size={16} aria-hidden="true" />
        </Button>
        <Button variant="ghost" onClick={() => onViewGaps(r.role_id)}>
          See skill gaps
        </Button>
      </div>
    </Card>
  );
};

export default RoleRecommendationCard;
