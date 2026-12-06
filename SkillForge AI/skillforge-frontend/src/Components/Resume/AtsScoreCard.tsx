import React, { useState } from 'react';
import { AtsResult, AtsCriteriaScores } from '../../API_Client/types';
import { Badge, Card, ProgressBar } from '../UI/primitives';
import DisclaimerBanner from '../Layout/DisclaimerBanner';

interface AtsScoreCardProps {
  result: AtsResult;
  className?: string;
}

// The five checks that make up the resume score.
const CRITERIA: Record<keyof AtsCriteriaScores, { label: string; description: string }> = {
  section_availability: {
    label: 'Sections',
    description: 'Has the usual sections: contact, skills, experience, education and projects.',
  },
  contact_information: {
    label: 'Contact details',
    description: 'Email, phone and profile links are present and easy to read.',
  },
  structure_formatting: {
    label: 'Layout & formatting',
    description: 'Clear headings, consistent dates, and no text hidden in images or tables.',
  },
  readability: {
    label: 'Readability',
    description: 'Short bullet points and sentences instead of dense paragraphs.',
  },
  skills_experience: {
    label: 'Skills & experience',
    description: 'Recognised skills, action verbs and measurable results.',
  },
};

function scoreLabel(score: number): { text: string; tone: 'success' | 'warning' | 'danger' } {
  if (score >= 80) return { text: 'Strong', tone: 'success' };
  if (score >= 65) return { text: 'Good, with room to improve', tone: 'warning' };
  return { text: 'Needs work', tone: 'danger' };
}

const SEVERITY = {
  high: { label: 'Important', tone: 'danger' as const },
  medium: { label: 'Worth fixing', tone: 'warning' as const },
  low: { label: 'Nice to have', tone: 'neutral' as const },
};

const SEVERITY_ORDER = { high: 0, medium: 1, low: 2 } as const;
const TIPS_SHOWN = 3;

/**
 * Resume score in one compact card (Phase F1, fits a 1366 × 768 laptop at 100% zoom):
 * score ring + the five checks on the left, the most important tips on the right, the rest behind "Show more".
 */
export const AtsScoreCard: React.FC<AtsScoreCardProps> = ({ result, className = '' }) => {
  const { total_score, criteria_scores, suggestions } = result;
  const label = scoreLabel(total_score);
  const [showAllTips, setShowAllTips] = useState(false);
  const tips = [...suggestions].sort((a, b) => SEVERITY_ORDER[a.severity] - SEVERITY_ORDER[b.severity]);
  const shownTips = showAllTips ? tips : tips.slice(0, TIPS_SHOWN);
  const hiddenCount = tips.length - shownTips.length;

  const checkList = (
    <dl className="flex flex-col gap-1.5 text-[13px] text-fg-muted">
      {(Object.keys(CRITERIA) as Array<keyof AtsCriteriaScores>).map((key) => (
        <div key={key}>
          <dt className="inline font-medium text-fg">{CRITERIA[key].label}: </dt>
          <dd className="inline">{CRITERIA[key].description}</dd>
        </div>
      ))}
    </dl>
  );

  return (
    <Card className={className}>
      <div className="grid grid-cols-1 gap-8 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]">
        <div>
          <div className="flex items-center gap-5">
            <div
              role="img"
              aria-label={`Resume score ${total_score} out of 100`}
              className="flex h-24 w-24 shrink-0 items-center justify-center rounded-full"
              style={{ background: `conic-gradient(var(--sf-accent) ${total_score}%, var(--sf-subtle) 0)` }}
            >
              <div className="flex h-[78px] w-[78px] flex-col items-center justify-center rounded-full bg-surface">
                <span className="text-2xl font-medium leading-none tracking-tight">{total_score}</span>
                <span className="mt-1 text-[11px] text-fg-muted">out of 100</span>
              </div>
            </div>
            <div className="min-w-0">
              <h2 className="text-lg font-medium tracking-tight">Your resume score</h2>
              <div className="mt-1.5">
                <Badge tone={label.tone}>{label.text}</Badge>
              </div>
              <p className="mt-1.5 text-[13px] text-fg-muted">From five checks hiring systems often use.</p>
            </div>
          </div>

          <ul className="mt-6 flex flex-col gap-3" aria-label="How you scored">
            {(Object.keys(CRITERIA) as Array<keyof AtsCriteriaScores>).map((key) => {
              const score = criteria_scores[key];
              return (
                <li key={key} className="grid grid-cols-[8.5rem_1fr_2rem] items-center gap-3" title={CRITERIA[key].description}>
                  <span className="truncate text-sm">{CRITERIA[key].label}</span>
                  <ProgressBar value={score} label={`${CRITERIA[key].label} score`} />
                  <span className="text-right text-sm font-semibold tabular-nums">{score}</span>
                </li>
              );
            })}
          </ul>
          {tips.length > 0 && (
            <details className="mt-3 text-[13px]">
              <summary className="cursor-pointer select-none font-medium hover:underline">What the checks mean</summary>
              <div className="mt-2">{checkList}</div>
            </details>
          )}
        </div>

        <div className="lg:border-l lg:border-line lg:pl-8">
          <h2 className="text-base font-semibold">How to improve</h2>
          {tips.length === 0 ? (
            <>
              <p className="mt-2 text-sm text-fg-muted">No changes needed. Nice work. This is what we checked:</p>
              <div className="mt-3">{checkList}</div>
            </>
          ) : (
            <ul className="mt-2 divide-y divide-line">
              {shownTips.map((s, i) => (
                <li key={i} className="py-3">
                  <div className="flex flex-wrap items-center gap-2">
                    <Badge tone={SEVERITY[s.severity].tone}>{SEVERITY[s.severity].label}</Badge>
                    <p className="text-sm font-semibold">{s.title}</p>
                  </div>
                  <p className="mt-1 text-[13px] leading-relaxed text-fg-muted">
                    {s.message}
                    {CRITERIA[s.criterion] && <span className="text-fg-subtle"> · {CRITERIA[s.criterion].label}</span>}
                  </p>
                </li>
              ))}
            </ul>
          )}
          {tips.length > TIPS_SHOWN && (
            <button
              type="button"
              onClick={() => setShowAllTips((v) => !v)}
              aria-expanded={showAllTips}
              className="mt-1 text-sm font-semibold underline-offset-2 hover:underline"
            >
              {showAllTips ? 'Show fewer tips' : `Show ${hiddenCount} more ${hiddenCount === 1 ? 'tip' : 'tips'}`}
            </button>
          )}
        </div>
      </div>

      <DisclaimerBanner type="ats" className="mt-6 border-t border-line pt-4" />
    </Card>
  );
};

export default AtsScoreCard;
