import React, { useId, useState } from 'react';
import { ArrowRight, Check, ChevronDown } from 'lucide-react';
import { CareerRecommendation, RecommendationFactor } from '../../API_Client/types';
import { Badge, Button, Card, ProgressBar } from '../UI/primitives';
import { cx } from '../../utils/ui';
import { explanationText, FACTORS, factorPoints } from '../../utils/recommendations';
import { joinNames } from '../../utils/gaps';
import { useProfile } from '../../context/ProfileContext';

interface RoleRecommendationCardProps {
  recommendation: CareerRecommendation;
  /** True when this role is the user's current target. */
  isTarget?: boolean;
  onSelectRole: (roleId: string) => void;
  /** Opens the skill gaps for this career without choosing it. */
  onViewGaps: (roleId: string) => void;
  /** Compact version for the journey page. */
  compact?: boolean;
  /** Show the score breakdown and required skills from the start. */
  defaultOpen?: boolean;
  className?: string;
}

const SCORE_OF: Record<RecommendationFactor, (r: CareerRecommendation) => number | null> = {
  skill_match: (r) => r.skill_match_score,
  semantic: (r) => r.semantic_score,
  market_demand: (r) => r.demand_score,
  interest: (r) => r.interest_score,
};

export const RoleRecommendationCard: React.FC<RoleRecommendationCardProps> = ({
  recommendation: r,
  isTarget = false,
  onSelectRole,
  onViewGaps,
  compact = false,
  defaultOpen = false,
  className = '',
}) => {
  const [open, setOpen] = useState(defaultOpen);
  const detailsId = useId();
  const { roles } = useProfile();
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

  const points = factorPoints(r);
  const required = r.required_skills ?? [];
  // Phase F3b: what the career is like as a first job (from the career list)
  const role = roles.find((x) => x.role_id === r.role_id);
  const related = (role?.related_roles ?? []).map((id) => roles.find((x) => x.role_id === id)?.title).filter(Boolean) as string[];
  const facts = role?.first_job_titles?.length
    ? [
        { label: 'First jobs', value: joinNames(role.first_job_titles.slice(0, 3)) },
        {
          label: 'Ready for a first job in',
          value: role.months_min && role.months_max ? `about ${role.months_min} to ${role.months_max} months of study` : 'Not known yet',
        },
        { label: 'Where it leads', value: joinNames(role.leads_to ?? []) },
      ]
    : [];

  return (
    <Card className={cx('motion-safe:transition-[transform,box-shadow] motion-safe:duration-300 motion-safe:ease-[cubic-bezier(0.22,1,0.36,1)] motion-safe:hover:-translate-y-0.5 hover:shadow-[0_8px_24px_-12px_rgb(0_0_0/0.18)]', isTarget && 'border-2 border-accent', className)}>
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

      <p className="mt-4 text-sm leading-relaxed text-fg-muted">{explanationText(r.explanation)}</p>

      {facts.length > 0 && (
        <dl className="mt-4 grid grid-cols-1 gap-x-6 gap-y-3 rounded-xl bg-soft p-4 text-[13px] sm:grid-cols-3">
          {facts.map((f) => (
            <div key={f.label}>
              <dt className="text-fg-subtle">{f.label}</dt>
              <dd className="mt-0.5 font-medium leading-snug">{f.value}</dd>
            </div>
          ))}
        </dl>
      )}

      <div className="mt-5 grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div>
          <p className="mb-2 text-[13px] font-semibold">Skills you already have</p>
          <div className="flex flex-wrap gap-1.5">
            {r.top_matching_skills.length ? (
              r.top_matching_skills.map((s) => (
                <Badge key={s} tone="success">{s}</Badge>
              ))
            ) : (
              <span className="text-[13px] text-fg-muted">None of its skills yet.</span>
            )}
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

      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        aria-expanded={open}
        aria-controls={detailsId}
        className="mt-5 flex items-center gap-1.5 text-[13px] font-semibold underline-offset-2 hover:underline"
      >
        <ChevronDown size={15} aria-hidden="true" className={cx('motion-safe:transition-transform', open && 'rotate-180')} />
        How the {Math.round(r.final_score)}% adds up
      </button>

      {open && (
        <div id={detailsId} className="motion-safe:animate-[sf-fade-in_200ms_ease-out]">
          <ul className="mt-4 grid grid-cols-1 gap-x-8 gap-y-4 sm:grid-cols-2">
            {FACTORS.map((f) => {
              const score = SCORE_OF[f.key](r);
              const added = points[f.key];
              return (
                <li key={f.key}>
                  <div className="mb-1 flex items-baseline justify-between gap-3 text-[13px]">
                    <span className="font-medium" title={f.help}>{f.label}</span>
                    <span className={cx('tabular-nums', added === null ? 'text-fg-subtle' : 'text-fg')}>
                      {added === null ? 'Not used' : `+${added.toFixed(1)} points`}
                    </span>
                  </div>
                  <ProgressBar value={score ?? 0} label={`${f.label}: ${score === null ? 'not used' : `${Math.round(score)}%`}`} className={score === null ? 'opacity-40' : ''} />
                  <p className="mt-1 text-[12px] text-fg-subtle">
                    {score === null ? f.notUsed : f.key === 'market_demand' && r.post_count
                      ? `${Math.round(score)}% · in ${r.post_count} ${r.sample_data ? 'sample ' : ''}job posts`
                      : `${Math.round(score)}% · ${f.help}`}
                  </p>
                </li>
              );
            })}
          </ul>
          {r.sample_data && r.post_count ? (
            <p className="mt-3 text-[12px] text-fg-subtle">
              The job posts are sample data made for testing, not real adverts.
            </p>
          ) : null}

          {related.length > 0 && (
            <p className="mt-5 text-[13px]">
              <span className="font-semibold">Easy switches from here: </span>
              <span className="text-fg-muted">{joinNames(related)}</span>
            </p>
          )}

          {required.length > 0 && (
            <div className="mt-5">
              <p className="mb-2 text-[13px] font-semibold">Required skills for this career</p>
              <div className="flex flex-wrap gap-1.5">
                {required.map((s) => (
                  <Badge key={s} tone="outline">{s}</Badge>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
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
