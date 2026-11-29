import React from 'react';
import { AtsResult, AtsCriteriaScores } from '../../API_Client/types';
import { Badge, Card, ProgressBar, SectionTitle } from '../UI/primitives';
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

export const AtsScoreCard: React.FC<AtsScoreCardProps> = ({ result, className = '' }) => {
  const { total_score, criteria_scores, suggestions } = result;
  const label = scoreLabel(total_score);

  return (
    <Card className={className}>
      <div className="flex flex-wrap items-center gap-6 border-b border-line pb-6">
        <div
          role="img"
          aria-label={`Resume score ${total_score} out of 100`}
          className="flex h-28 w-28 shrink-0 items-center justify-center rounded-full"
          style={{ background: `conic-gradient(var(--sf-primary) ${total_score}%, var(--sf-subtle) 0)` }}
        >
          <div className="flex h-[92px] w-[92px] flex-col items-center justify-center rounded-full bg-surface">
            <span className="text-3xl font-medium tracking-tight">{total_score}</span>
            <span className="text-xs text-fg-muted">out of 100</span>
          </div>
        </div>
        <div className="min-w-0 flex-1">
          <h2 className="text-xl font-medium tracking-tight">Your resume score</h2>
          <div className="mt-2">
            <Badge tone={label.tone}>{label.text}</Badge>
          </div>
          <p className="mt-2 text-sm text-fg-muted">
            Based on five checks that applicant tracking systems commonly look at.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-8 pt-6 lg:grid-cols-2">
        <div>
          <SectionTitle title="How you scored" />
          <ul className="flex flex-col gap-4">
            {(Object.keys(CRITERIA) as Array<keyof AtsCriteriaScores>).map((key) => {
              const score = criteria_scores[key];
              return (
                <li key={key}>
                  <div className="mb-1.5 flex items-baseline justify-between gap-3">
                    <span className="text-sm font-medium">{CRITERIA[key].label}</span>
                    <span className="text-sm font-semibold">{score}</span>
                  </div>
                  <ProgressBar value={score} label={`${CRITERIA[key].label} score`} />
                  <p className="mt-1.5 text-[13px] text-fg-muted">{CRITERIA[key].description}</p>
                </li>
              );
            })}
          </ul>
        </div>

        <div>
          <SectionTitle title="How to improve" description={suggestions.length ? undefined : 'No changes needed. Nice work.'} />
          <ul className="flex flex-col gap-3">
            {suggestions.map((s, i) => (
              <li key={i} className="rounded-xl border border-line p-4">
                <div className="mb-1 flex flex-wrap items-center gap-2">
                  <Badge tone={SEVERITY[s.severity].tone}>{SEVERITY[s.severity].label}</Badge>
                  <span className="text-xs text-fg-muted">{CRITERIA[s.criterion]?.label}</span>
                </div>
                <p className="text-sm font-semibold">{s.title}</p>
                <p className="mt-1 text-sm text-fg-muted">{s.message}</p>
              </li>
            ))}
          </ul>
        </div>
      </div>

      <DisclaimerBanner type="ats" className="mt-6 border-t border-line pt-4" />
    </Card>
  );
};

export default AtsScoreCard;
