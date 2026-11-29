import React from 'react';
import { TrendingUp } from 'lucide-react';
import { MarketInsight } from '../../API_Client/types';
import { Badge, Card, ProgressBar, SectionTitle } from '../UI/primitives';
import DisclaimerBanner from '../Layout/DisclaimerBanner';
import type { BadgeTone } from '../UI/primitives';

interface MarketInsightsPanelProps {
  insights?: MarketInsight[];
  marketDataUsed?: boolean;
  className?: string;
}

const DEMAND: Record<MarketInsight['demand_level'], { label: string; tone: BadgeTone }> = {
  high: { label: 'High demand', tone: 'solid' },
  rising: { label: 'Rising', tone: 'success' },
  moderate: { label: 'Moderate', tone: 'outline' },
  low: { label: 'Low demand', tone: 'neutral' },
};

/**
 * What job postings ask for. Kept apart from the role's required skills
 * so the user can tell the two apart.
 */
export const MarketInsightsPanel: React.FC<MarketInsightsPanelProps> = ({ insights = [], marketDataUsed = true, className = '' }) => {
  const available = marketDataUsed && insights.length > 0;

  return (
    <Card className={className}>
      <SectionTitle
        title="What employers are asking for"
        description="From recent job posts for this role. This is extra context, separate from the skills the role requires."
      />
      {!available ? (
        <p className="rounded-xl bg-soft p-4 text-sm text-fg-muted">
          We don’t have enough job post data for this role yet, so your gaps are based on the role’s requirements only.
        </p>
      ) : (
        <>
          <ul className="flex flex-col gap-4">
            {insights.map((m) => (
              <li key={m.skill_name}>
                <div className="mb-1.5 flex flex-wrap items-center justify-between gap-2">
                  <span className="text-sm font-semibold">{m.skill_name}</span>
                  <span className="flex items-center gap-2">
                    <Badge tone={DEMAND[m.demand_level].tone}>{DEMAND[m.demand_level].label}</Badge>
                    <span className="flex items-center gap-1 text-[13px] font-medium text-fg-muted">
                      <TrendingUp size={14} aria-hidden="true" />
                      {m.growth_trend}
                    </span>
                  </span>
                </div>
                <ProgressBar value={m.frequency_percent} label={`${m.skill_name} appears in ${m.frequency_percent}% of posts`} />
                <p className="mt-1.5 text-[13px] text-fg-muted">
                  In {m.frequency_percent}% of posts. {m.note}
                </p>
              </li>
            ))}
          </ul>
          <DisclaimerBanner type="market" className="mt-5" />
        </>
      )}
    </Card>
  );
};

export default MarketInsightsPanel;
