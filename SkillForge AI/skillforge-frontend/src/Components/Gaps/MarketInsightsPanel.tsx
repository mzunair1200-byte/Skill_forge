import React from 'react';
import { TrendingUp } from 'lucide-react';
import { MarketDataInfo, MarketInsight } from '../../API_Client/types';
import { Badge, Card, ProgressBar, SectionTitle } from '../UI/primitives';
import DisclaimerBanner from '../Layout/DisclaimerBanner';
import type { BadgeTone } from '../UI/primitives';

interface MarketInsightsPanelProps {
  insights?: MarketInsight[];
  marketDataUsed?: boolean;
  marketData?: MarketDataInfo;
  className?: string;
}

const DEMAND: Record<MarketInsight['demand_level'], { label: string; tone: BadgeTone }> = {
  high: { label: 'High demand', tone: 'solid' },
  rising: { label: 'Rising', tone: 'success' },
  moderate: { label: 'Moderate', tone: 'outline' },
  low: { label: 'Low demand', tone: 'neutral' },
};

const InsightRow: React.FC<{ m: MarketInsight; posts: string }> = ({ m, posts }) => (
  <li>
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
    <ProgressBar value={m.frequency_percent} label={`${m.skill_name} appears in ${m.frequency_percent}% of ${posts}`} />
    <p className="mt-1.5 text-[13px] text-fg-muted">{m.note}</p>
  </li>
);

/**
 * What job postings ask for. Kept apart from the role's required skills (FR-29) so the user can tell the two
 * apart. Skills that are common in posts but not on the role's list (FR-28) get their own short list.
 * Sample (synthetic) job data is always labelled as sample data.
 */
export const MarketInsightsPanel: React.FC<MarketInsightsPanelProps> = ({
  insights = [],
  marketDataUsed = true,
  marketData,
  className = '',
}) => {
  const available = marketDataUsed && insights.length > 0;
  const sample = marketData?.sample_data ?? false;
  const posts = sample ? 'sample job posts' : 'job posts';
  const roleSkills = insights.filter((m) => m.in_role_profile !== false);
  const extras = insights.filter((m) => m.in_role_profile === false);

  return (
    <Card className={className}>
      <SectionTitle
        title="What employers are asking for"
        description={
          marketData
            ? `From ${marketData.role_post_count} ${posts} for this role${sample ? ' (made for testing, not real adverts)' : ''}. This is extra context, separate from the skills the role requires.`
            : 'From recent job posts for this role. This is extra context, separate from the skills the role requires.'
        }
      />
      {!available ? (
        <p className="rounded-xl bg-soft p-4 text-sm text-fg-muted">
          We don’t have enough job post data for this role yet, so your gaps are based on the role’s requirements only.
        </p>
      ) : (
        <>
          {roleSkills.length > 0 && (
            <ul className="flex flex-col gap-4">
              {roleSkills.map((m) => (
                <InsightRow key={m.skill_name} m={m} posts={posts} />
              ))}
            </ul>
          )}
          {extras.length > 0 && (
            <div className="mt-6 border-t border-line pt-5">
              <p className="text-sm font-semibold">Also common in these posts</p>
              <p className="mt-1 mb-4 text-[13px] text-fg-muted">
                Not on this career’s skill list, so they don’t change your match. Worth knowing about.
              </p>
              <ul className="flex flex-col gap-4">
                {extras.map((m) => (
                  <InsightRow key={m.skill_name} m={m} posts={posts} />
                ))}
              </ul>
            </div>
          )}
          <DisclaimerBanner type={sample ? 'sampleMarket' : 'market'} className="mt-5" />
        </>
      )}
    </Card>
  );
};

export default MarketInsightsPanel;
