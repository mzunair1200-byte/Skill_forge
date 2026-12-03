import React from 'react';
import { JOURNEY_STEPS } from '../../utils/journey';
import { cx } from '../../utils/ui';
import { prefersReducedMotion, useMounted } from '../../utils/motion';
import type { PageId } from '../Layout/AppShell';

interface JourneyStepsProps {
  done: Set<number>;
  current: number | null;
  onNavigate: (page: PageId) => void;
  /** Short notes under each step title, keyed by step number. */
  notes?: Record<number, string>;
}

/** The progress tracker: a bar per step, filled when the step is done; next-phase steps get a dashed line. */
export const JourneySteps: React.FC<JourneyStepsProps> = ({ done, current, onNavigate, notes = {} }) => {
  const mounted = useMounted();
  const reduced = prefersReducedMotion();
  return (
  <ol aria-label="Your progress" className="grid grid-cols-1 gap-x-4 gap-y-5 sm:grid-cols-4 lg:grid-cols-7">
    {JOURNEY_STEPS.map((step) => {
      const isDone = done.has(step.number);
      const isCurrent = current === step.number;
      const status = step.soon ? 'Coming soon' : isDone ? 'Done' : isCurrent ? 'Up next' : 'Not started';
      return (
        <li key={step.number}>
          <button
            type="button"
            onClick={() => onNavigate(step.page)}
            aria-current={isCurrent ? 'step' : undefined}
            className="group flex w-full flex-col items-start gap-3 text-left"
          >
            <span
              aria-hidden="true"
              className={cx(
                'relative h-1 w-full overflow-hidden rounded-full',
                step.soon ? 'border-t border-dashed border-line-strong bg-transparent' : isCurrent && !isDone ? 'bg-fg-subtle' : 'bg-line'
              )}
            >
              {/* Done steps fill from the left, one after another (Phase E6). */}
              {isDone && (
                <span
                  className="absolute inset-0 origin-left rounded-full bg-accent motion-safe:transition-transform motion-safe:duration-[600ms] motion-safe:ease-[cubic-bezier(0.22,1,0.36,1)]"
                  style={{ transform: `scaleX(${mounted || reduced ? 1 : 0})`, transitionDelay: `${(step.number - 1) * 90}ms` }}
                />
              )}
            </span>
            <span className="flex w-full items-baseline gap-2">
              <span className="text-[13px] tabular-nums text-fg-subtle">0{step.number}</span>
              <span className={cx('text-[15px] font-medium group-hover:underline group-hover:underline-offset-4', step.soon ? 'text-fg-subtle' : !isDone && !isCurrent && 'text-fg-muted')}>
                {step.title}
              </span>
            </span>
            <span className="-mt-1.5 pl-7 text-[13px] text-fg-muted">
              <span className="sr-only">{status}. </span>
              {step.soon ? status : notes[step.number] ?? status}
            </span>
          </button>
        </li>
      );
    })}
  </ol>
  );
};

export default JourneySteps;
