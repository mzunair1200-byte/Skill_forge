import React from 'react';
import { Clock, ExternalLink } from 'lucide-react';
import { LearningStep } from '../../API_Client/types';
import { Badge } from '../UI/primitives';

interface LearningStepCardProps {
  step: LearningStep;
  isLast?: boolean;
}

const RESOURCE_TYPE: Record<string, string> = {
  course: 'Course',
  tutorial: 'Tutorial',
  documentation: 'Docs',
  book: 'Book',
  project: 'Project',
};

/** One step of the learning plan, drawn as a timeline item. */
export const LearningStepCard: React.FC<LearningStepCardProps> = ({ step, isLast = false }) => {
  const noResources = step.no_resources_found || step.resources.length === 0;

  return (
    <li className="relative flex gap-4 sm:gap-5">
      <div className="flex flex-col items-center">
        <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-primary text-sm font-semibold text-primary-fg">
          {step.step_order}
        </span>
        {!isLast && <span className="mt-2 w-px flex-1 bg-line-strong" aria-hidden="true" />}
      </div>

      <div className="mb-8 min-w-0 flex-1 rounded-2xl border border-line bg-surface p-5">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h3 className="text-base font-semibold">{step.skill_name}</h3>
            {step.added_as_prerequisite && (
              <p className="mt-1 text-[13px] text-fg-muted">
                Learn this first{step.prerequisite_for ? `, you’ll need it for ${step.prerequisite_for}` : ''}.
              </p>
            )}
          </div>
          <span className="flex items-center gap-1.5 text-[13px] font-medium text-fg-muted">
            <Clock size={14} aria-hidden="true" />
            About {step.estimated_duration_weeks} {step.estimated_duration_weeks === 1 ? 'week' : 'weeks'}
          </span>
        </div>
        <p className="mt-2 text-sm text-fg-muted">{step.reason}</p>

        <div className="mt-4">
          {noResources ? (
            <p className="rounded-xl bg-soft p-3 text-sm text-fg-muted">
              We couldn’t find a learning resource that’s a good enough match for this skill. Try the official documentation to get started.
            </p>
          ) : (
            <ul className="flex flex-col gap-2">
              {step.resources.map((res) => (
                <li key={res.resource_id} className="rounded-xl border border-line p-3.5 transition-colors duration-150 hover:border-line-strong hover:bg-soft">
                  <div className="flex flex-wrap items-center gap-2">
                    <a
                      href={res.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1.5 text-sm font-semibold underline-offset-2 hover:underline"
                    >
                      {res.title}
                      <ExternalLink size={13} aria-hidden="true" />
                      <span className="sr-only">(opens in a new tab)</span>
                    </a>
                    <Badge tone="outline">{RESOURCE_TYPE[res.resource_type] ?? res.resource_type}</Badge>
                  </div>
                  <p className="mt-1 text-[13px] text-fg-muted">
                    {res.source}
                    {res.estimated_hours ? ` · about ${res.estimated_hours} hours` : ''}
                  </p>
                  <p className="mt-1.5 text-sm text-fg-muted">{res.description}</p>
                  {res.topics.length > 0 && (
                    <div className="mt-2 flex flex-wrap gap-1.5" aria-label="Covers">
                      {res.topics.map((t) => (
                        <Badge key={t}>{t}</Badge>
                      ))}
                    </div>
                  )}
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </li>
  );
};

export default LearningStepCard;
