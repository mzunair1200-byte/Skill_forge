import React, { useEffect, useState } from 'react';
import { Check, FileText, Gauge, LayoutList, Link2, Loader2, Save, ScanSearch, type LucideIcon } from 'lucide-react';
import type { AnalysisStage, AnalysisStageKey } from '../../API_Client/types';
import { Badge, Button } from '../UI/primitives';
import { cx } from '../../utils/ui';

/**
 * Resume processing view (plan Phase E1): one small "agent" per real analysis stage.
 *
 * Honest by design: while the server is working, only the first agent shows "working" (we don't know more than
 * that). When the response arrives, the real stages are played back in order with their real numbers, about
 * STEP_MS each (≤ ~3 s in total) so they can be read, then the results are shown. "Skip" jumps straight to them.
 * Under prefers-reduced-motion the same steps appear without transitions or pulsing (`motion-safe:` classes).
 */

interface AnalysisAgentsProps {
  /** null while the request is still running. */
  stages: AnalysisStage[] | null;
  /** What is happening while we wait, e.g. "Uploading your file". */
  waitingText: string;
  /** Example-data mode: the numbers are fixed examples. */
  example?: boolean;
  onDone: () => void;
}

const AGENTS: { key: AnalysisStageKey; name: string; label: string; icon: LucideIcon }[] = [
  { key: 'read', name: 'Reader', label: 'Reading your file', icon: FileText },
  { key: 'sections', name: 'Organiser', label: 'Finding sections', icon: LayoutList },
  { key: 'extract', name: 'Skill spotter', label: 'Spotting skills', icon: ScanSearch },
  { key: 'match', name: 'Matcher', label: 'Matching to our skill list', icon: Link2 },
  { key: 'score', name: 'Scorer', label: 'Scoring your resume', icon: Gauge },
  { key: 'save', name: 'Recorder', label: 'Saving your results', icon: Save },
];

const STEP_MS = 450; // per stage: readable, and 6 stages stay under 3 s
const END_PAUSE_MS = 700; // last stage stays visible a moment before the results

type AgentState = 'waiting' | 'working' | 'done';

function formatMs(ms: number): string {
  return ms < 1000 ? `${Math.max(ms, 1)} ms` : `${(ms / 1000).toFixed(1)} s`;
}

export const AnalysisAgents: React.FC<AnalysisAgentsProps> = ({ stages, waitingText, example, onDone }) => {
  // Number of stages already played back.
  const [shown, setShown] = useState(0);

  useEffect(() => {
    if (!stages) return;
    if (shown >= stages.length) {
      const t = setTimeout(onDone, END_PAUSE_MS);
      return () => clearTimeout(t);
    }
    const t = setTimeout(() => setShown((n) => n + 1), STEP_MS);
    return () => clearTimeout(t);
  }, [stages, shown, onDone]);

  const byKey = new Map((stages ?? []).map((s) => [s.key, s]));
  const finished = !!stages && shown >= stages.length;
  const totalMs = (stages ?? []).reduce((sum, s) => sum + s.ms, 0);

  const stateOf = (index: number): AgentState => {
    if (!stages) return index === 0 ? 'working' : 'waiting';
    if (index < shown) return 'done';
    return index === shown ? 'working' : 'waiting';
  };

  const current = stages ? stages[Math.min(shown, stages.length - 1)] : null;

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="text-xl font-medium tracking-tight">
            {finished ? 'Your resume is ready' : 'Analysing your resume'}
          </h2>
          <p className="mt-1 text-sm text-fg-muted">
            {stages
              ? `Each step below is a real part of the analysis${example ? '' : ', with the numbers from your resume'}. The whole analysis took ${formatMs(totalMs)}.`
              : `${waitingText}…`}
          </p>
        </div>
        <div className="flex items-center gap-2">
          {example && <Badge tone="outline">Example numbers</Badge>}
          {stages && !finished && (
            <Button variant="ghost" size="sm" onClick={onDone}>
              Skip
            </Button>
          )}
        </div>
      </div>

      {/* Screen readers hear each step once, as it is shown. */}
      <p className="sr-only" role="status" aria-live="polite">
        {!stages ? `${waitingText}.` : finished ? 'Analysis finished.' : current ? `${current.label}: ${current.detail}` : ''}
      </p>

      <ol className="flex flex-col">
        {AGENTS.map((agent, index) => {
          const state = stateOf(index);
          const stage = byKey.get(agent.key);
          const Icon = agent.icon;
          const isLast = index === AGENTS.length - 1;
          return (
            <li key={agent.key} className="grid grid-cols-[2.5rem_1fr] gap-x-4">
              {/* Agent + the line handing over to the next one */}
              <div className="flex flex-col items-center">
                <span
                  className={cx(
                    'relative flex h-10 w-10 shrink-0 items-center justify-center rounded-full border motion-safe:transition-colors motion-safe:duration-300',
                    state === 'done' && 'border-accent bg-accent text-white dark:text-zinc-950',
                    state === 'working' && 'border-accent bg-accent-soft text-accent-text',
                    state === 'waiting' && 'border-line bg-surface text-fg-subtle'
                  )}
                  aria-hidden="true"
                >
                  {state === 'working' && (
                    <span className="absolute inset-0 rounded-full border border-accent motion-safe:animate-ping" />
                  )}
                  {state === 'done' ? <Check size={18} /> : <Icon size={18} />}
                </span>
                {!isLast && (
                  <span className="relative my-1 w-px flex-1 bg-line" aria-hidden="true">
                    <span
                      className={cx(
                        'absolute inset-0 origin-top bg-accent motion-safe:transition-transform motion-safe:duration-300',
                        state === 'done' ? 'scale-y-100' : 'scale-y-0'
                      )}
                    />
                  </span>
                )}
              </div>

              <div className={cx('min-w-0 pt-1.5', isLast ? 'pb-0' : 'pb-5')}>
                <div className="relative flex flex-wrap items-baseline gap-x-2">
                  {/* During playback the active agent "selects" its step, like a design-tool selection box (Phase E6). */}
                  {state === 'working' && stages && (
                    <span
                      aria-hidden="true"
                      className="pointer-events-none absolute -inset-x-2 -inset-y-1 hidden rounded-md border border-accent motion-safe:block motion-safe:animate-[sf-draw-box_300ms_cubic-bezier(0.22,1,0.36,1)_both]"
                    >
                      <span className="absolute -left-1 -top-1 h-1.5 w-1.5 rounded-[1px] border border-accent bg-surface" />
                      <span className="absolute -bottom-1 -right-1 h-1.5 w-1.5 rounded-[1px] border border-accent bg-surface" />
                    </span>
                  )}
                  <p className={cx('text-[15px] font-medium', state === 'waiting' && 'text-fg-subtle')}>
                    {stage?.label ?? agent.label}
                  </p>
                  <span className="text-xs text-fg-subtle">{agent.name}</span>
                </div>
                <p className="mt-0.5 min-h-5 text-sm">
                  {state === 'done' && stage ? (
                    <span className="text-fg-muted motion-safe:animate-[sf-fade-in_300ms_ease-out]">
                      {stage.detail}
                      <span className="ml-2 font-mono text-xs text-fg-subtle">{formatMs(stage.ms)}</span>
                    </span>
                  ) : state === 'working' && !stages ? (
                    /* Only while the real request runs: during playback the work is already done. */
                    <span className="inline-flex items-center gap-1.5 text-accent-text">
                      <Loader2 size={14} className="motion-safe:animate-spin" aria-hidden="true" />
                      Working…
                    </span>
                  ) : state === 'waiting' ? (
                    <span className="text-fg-subtle">Waiting</span>
                  ) : null}
                </p>
              </div>
            </li>
          );
        })}
      </ol>
    </div>
  );
};

export default AnalysisAgents;
