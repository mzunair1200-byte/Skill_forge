import React, { useEffect } from 'react';
import { useProfile } from '../context/ProfileContext';
import { PageId } from '../Components/Layout/AppShell';
import SkillGapTable from '../Components/Gaps/SkillGapTable';
import MarketInsightsPanel from '../Components/Gaps/MarketInsightsPanel';
import DisclaimerBanner from '../Components/Layout/DisclaimerBanner';
import LoadingSpinner from '../Components/Common/LoadingSpinner';
import ErrorAlert from '../Components/Common/ErrorAlert';
import NeedsResume from '../Components/Common/NeedsResume';
import StepFooter from '../Components/Journey/StepFooter';
import { Card, PageHeader, SelectField } from '../Components/UI/primitives';
import { stepLabel } from '../utils/journey';

interface SkillGapPageProps {
  onNavigate: (page: PageId) => void;
}

export const SkillGapPage: React.FC<SkillGapPageProps> = ({ onNavigate }) => {
  const { profile, hasSkillData, roles, selectedRoleId, setSelectedRoleId, skillGapReport, loadSkillGap, loading, error } = useProfile();
  const needsResume = !!profile && !hasSkillData;

  // Load (or reload) the report whenever the target role or profile changes.
  useEffect(() => {
    if (profile && hasSkillData && selectedRoleId && (!skillGapReport || skillGapReport.role_id !== selectedRoleId)) {
      loadSkillGap(selectedRoleId);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedRoleId, profile?.profile_id, hasSkillData, skillGapReport === null]);

  const summary = skillGapReport?.summary;
  const segments = summary
    ? [
        { label: 'You have', count: summary.matched_count, className: 'bg-primary' },
        { label: 'Partly there', count: summary.partial_count, className: 'bg-warning-fill' },
        { label: 'Missing', count: summary.missing_count, className: 'bg-line-strong' },
      ]
    : [];

  return (
    <div className="flex flex-col gap-8">
      <PageHeader
        eyebrow={stepLabel('gaps')}
        title="Your skill gaps"
        description="See which skills you already have for your career goal, and which ones you still need. Use the menu to look at other careers."
        actions={
          <SelectField label="Career" value={selectedRoleId} onChange={(e) => setSelectedRoleId(e.target.value)} className="min-w-64">
            {roles.map((r) => (
              <option key={r.role_id} value={r.role_id}>
                {r.title}
              </option>
            ))}
          </SelectField>
        }
      />

      {needsResume && <NeedsResume what="your skill gaps" onNavigate={onNavigate} />}
      {!needsResume && error && <ErrorAlert message={error} onRetry={() => loadSkillGap(selectedRoleId)} />}

      {needsResume ? null : loading && !skillGapReport ? (
        <LoadingSpinner message="Comparing your skills with this career…" />
      ) : (
        skillGapReport &&
        summary && (
          <>
            <Card>
              <div className="flex flex-wrap items-end justify-between gap-4">
                <div>
                  <p className="text-sm font-medium text-fg-muted">Match for {skillGapReport.role_title}</p>
                  <p className="text-4xl font-medium tracking-tight">{Math.round(summary.match_percentage)}%</p>
                </div>
                <p className="text-sm text-fg-muted">
                  {summary.matched_count} of {summary.total_required} required skills covered
                </p>
              </div>
              <div className="mt-5 flex h-3 w-full gap-0.5 overflow-hidden rounded-full" aria-hidden="true">
                {segments.map((s) =>
                  s.count > 0 ? <div key={s.label} className={s.className} style={{ flex: s.count }} /> : null
                )}
              </div>
              <ul className="mt-3 flex flex-wrap gap-x-6 gap-y-2 text-sm">
                {segments.map((s) => (
                  <li key={s.label} className="flex items-center gap-2">
                    <span className={`h-2.5 w-2.5 rounded-sm ${s.className}`} aria-hidden="true" />
                    <span className="font-semibold">{s.count}</span>
                    <span className="text-fg-muted">{s.label}</span>
                  </li>
                ))}
              </ul>
            </Card>

            <div className="grid grid-cols-1 items-start gap-4 lg:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
              <SkillGapTable items={skillGapReport.items} sampleData={skillGapReport.market_data?.sample_data ?? false} />
              <MarketInsightsPanel
                insights={skillGapReport.market_insights}
                marketDataUsed={skillGapReport.market_data_used}
                marketData={skillGapReport.market_data}
              />
            </div>

            <StepFooter
              text={
                summary.missing_count + summary.partial_count > 0
                  ? 'Get a step-by-step plan to learn these skills, starting with the basics.'
                  : 'You already have every required skill. Your learning plan can help you go deeper.'
              }
              actionLabel="Compare careers"
              target="recommendations"
              onNavigate={onNavigate}
            />
          </>
        )
      )}

      <DisclaimerBanner />
    </div>
  );
};

export default SkillGapPage;
