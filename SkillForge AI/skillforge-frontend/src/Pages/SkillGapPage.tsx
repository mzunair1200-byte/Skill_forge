import React, { useEffect, useState } from 'react';
import { useProfile } from '../context/ProfileContext';
import { PageId } from '../Components/Layout/AppShell';
import SkillGapTable from '../Components/Gaps/SkillGapTable';
import MarketInsightsPanel from '../Components/Gaps/MarketInsightsPanel';
import GapCategoryChart from '../Components/Gaps/GapCategoryChart';
import DisclaimerBanner from '../Components/Layout/DisclaimerBanner';
import LoadingSpinner from '../Components/Common/LoadingSpinner';
import ErrorAlert from '../Components/Common/ErrorAlert';
import NeedsResume from '../Components/Common/NeedsResume';
import StepFooter from '../Components/Journey/StepFooter';
import { Button, Card, PageHeader, SelectField } from '../Components/UI/primitives';
import { stepLabel } from '../utils/journey';
import { cx, inputClass } from '../utils/ui';
import { useCountUp, useMounted } from '../utils/motion';
import type { SkillGapReport } from '../API_Client/types';
import * as api from '../API_Client/skillforgeApi';

interface SkillGapPageProps {
  onNavigate: (page: PageId) => void;
}

type Mode = 'career' | 'job';

const MIN_CHARS = 20;
const MAX_CHARS = 8000;

/** Match number, segmented bar and (when job data was used) where the priorities come from. */
const MatchCard: React.FC<{ report: SkillGapReport }> = ({ report }) => {
  const { summary } = report;
  const shown = useCountUp(Math.round(summary.match_percentage));
  const mounted = useMounted();
  const segments = [
    { label: 'You have', count: summary.matched_count, className: 'bg-primary' },
    { label: 'Partly there', count: summary.partial_count, className: 'bg-warning-fill' },
    { label: 'Missing', count: summary.missing_count, className: 'bg-line-strong' },
  ];
  const fromJob = report.source === 'job_description';
  const total = Math.max(1, summary.total_required);

  return (
    <Card>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-sm font-medium text-fg-muted">Match for {report.role_title}</p>
          <p className="text-4xl font-medium tracking-tight tabular-nums" aria-label={`${Math.round(summary.match_percentage)}%`}>
            {Math.round(shown)}%
          </p>
        </div>
        <p className="text-sm text-fg-muted">
          {summary.matched_count} of {summary.total_required} {fromJob ? 'skills in this job post' : 'required skills'} covered
        </p>
      </div>
      {/* Each segment grows from 0 to its share; reduced motion turns the transition off. */}
      <div className="mt-5 flex h-3 w-full gap-0.5 overflow-hidden rounded-full bg-subtle" aria-hidden="true">
        {segments.map((s) =>
          s.count > 0 ? (
            <div
              key={s.label}
              className={cx(s.className, 'motion-safe:transition-[width] motion-safe:duration-700 motion-safe:ease-out')}
              style={{ width: mounted ? `${(s.count / total) * 100}%` : '0%' }}
            />
          ) : null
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
      {report.market_data_used && report.market_data && (
        <p className="mt-4 border-t border-line pt-3 text-[13px] text-fg-muted">
          Priorities also use {report.market_data.role_post_count}{' '}
          {report.market_data.sample_data ? 'sample job posts for this career (synthetic data made for testing, not real adverts).' : 'job posts for this career.'}
        </p>
      )}
      {fromJob && (
        <p className="mt-4 border-t border-line pt-3 text-[13px] text-fg-muted">
          Based on the job post you pasted: skills under “nice to have” count as less important. Job post data isn’t used here.
        </p>
      )}
    </Card>
  );
};

const ReportView: React.FC<{ report: SkillGapReport }> = ({ report }) => {
  const fromJob = report.source === 'job_description';
  return (
    <>
      <MatchCard report={report} />
      <div className="grid grid-cols-1 items-start gap-4 lg:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
        <div className="flex min-w-0 flex-col gap-4">
          <SkillGapTable
            items={report.items}
            sampleData={report.market_data?.sample_data ?? false}
            fromJobPost={fromJob}
          />
          <GapCategoryChart items={report.items} />
        </div>
        {fromJob ? (
          <Card>
            <p className="text-sm text-fg-muted">
              Job post data is used for careers only. To see what employers ask for, choose a career at the top of the page.
            </p>
          </Card>
        ) : (
          <MarketInsightsPanel insights={report.market_insights} marketDataUsed={report.market_data_used} marketData={report.market_data} />
        )}
      </div>
    </>
  );
};

export const SkillGapPage: React.FC<SkillGapPageProps> = ({ onNavigate }) => {
  const { profile, hasSkillData, roles, selectedRoleId, setSelectedRoleId, skillGapReport, loadSkillGap, loading, error } = useProfile();
  const needsResume = !!profile && !hasSkillData;
  const [mode, setMode] = useState<Mode>('career');

  // Pasted job post: kept on this page only (it doesn't change the career shown elsewhere in the app).
  const [jobText, setJobText] = useState('');
  const [jobTitle, setJobTitle] = useState('');
  const [jobReport, setJobReport] = useState<SkillGapReport | null>(null);
  const [jobLoading, setJobLoading] = useState(false);
  const [jobError, setJobError] = useState<string | null>(null);

  // Load (or reload) the career report whenever the target role or profile changes.
  useEffect(() => {
    if (profile && hasSkillData && selectedRoleId && (!skillGapReport || skillGapReport.role_id !== selectedRoleId)) {
      loadSkillGap(selectedRoleId);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedRoleId, profile?.profile_id, hasSkillData, skillGapReport === null]);

  const analyseJob = async () => {
    if (!profile) return;
    setJobLoading(true);
    setJobError(null);
    try {
      setJobReport(await api.createJobPostSkillGapReport(profile.profile_id, jobText.trim(), jobTitle));
    } catch (err) {
      setJobError(err instanceof Error && err.message ? err.message : 'We couldn’t check this job post. Please try again.');
    } finally {
      setJobLoading(false);
    }
  };

  const chars = jobText.trim().length;
  const report = mode === 'career' ? skillGapReport : jobReport;

  return (
    <div className="flex flex-col gap-8">
      <PageHeader
        eyebrow={stepLabel('gaps')}
        title="Your skill gaps"
        description="See which skills you already have and which ones you still need, for a career or for a real job post you found."
        actions={
          mode === 'career' ? (
            <SelectField label="Career" value={selectedRoleId} onChange={(e) => setSelectedRoleId(e.target.value)} className="min-w-64">
              {roles.map((r) => (
                <option key={r.role_id} value={r.role_id}>
                  {r.title}
                </option>
              ))}
            </SelectField>
          ) : undefined
        }
      />

      {needsResume && <NeedsResume what="your skill gaps" onNavigate={onNavigate} />}

      {!needsResume && (
        <div role="group" aria-label="Compare with" className="flex w-full flex-wrap gap-1.5 sm:w-auto">
          {(
            [
              ['career', 'Choose a career'],
              ['job', 'Paste a job post'],
            ] as const
          ).map(([id, label]) => (
            <button
              key={id}
              type="button"
              aria-pressed={mode === id}
              onClick={() => setMode(id)}
              className={cx(
                'h-10 rounded-full px-4 text-sm font-medium transition-colors',
                mode === id ? 'bg-primary text-primary-fg' : 'border border-line text-fg-muted hover:bg-subtle'
              )}
            >
              {label}
            </button>
          ))}
        </div>
      )}

      {!needsResume && mode === 'job' && (
        <Card>
          <form
            className="flex flex-col gap-4"
            onSubmit={(e) => {
              e.preventDefault();
              if (chars >= MIN_CHARS) void analyseJob();
            }}
          >
            <div>
              <label htmlFor="job-title" className="mb-1.5 block text-sm font-medium">
                Job title <span className="font-normal text-fg-subtle">(optional)</span>
              </label>
              <input
                id="job-title"
                className={inputClass}
                value={jobTitle}
                maxLength={150}
                placeholder="e.g. Junior Data Analyst at a bank"
                onChange={(e) => setJobTitle(e.target.value)}
              />
            </div>
            <div>
              <label htmlFor="job-text" className="mb-1.5 block text-sm font-medium">
                Job post
              </label>
              <textarea
                id="job-text"
                className={cx(inputClass, '!h-auto min-h-56 resize-y py-3 leading-relaxed')}
                value={jobText}
                maxLength={MAX_CHARS}
                placeholder="Paste the whole job post here, including the requirements and the “nice to have” part."
                aria-describedby="job-text-count"
                onChange={(e) => setJobText(e.target.value)}
              />
              <p id="job-text-count" className="mt-1.5 text-[13px] text-fg-subtle">
                {chars.toLocaleString()} / {MAX_CHARS.toLocaleString()} characters
                {chars > 0 && chars < MIN_CHARS ? ` (at least ${MIN_CHARS})` : ''}
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-3">
              <Button type="submit" disabled={chars < MIN_CHARS || jobLoading}>
                {jobLoading ? 'Checking…' : 'Check my skills against this job'}
              </Button>
              <p className="text-[13px] text-fg-subtle">The post is only used for this check.</p>
            </div>
          </form>
        </Card>
      )}

      {!needsResume && mode === 'career' && error && <ErrorAlert message={error} onRetry={() => loadSkillGap(selectedRoleId)} />}
      {!needsResume && mode === 'job' && jobError && <ErrorAlert title="We couldn’t check this job post" message={jobError} />}

      {needsResume ? null : mode === 'career' && loading && !skillGapReport ? (
        <LoadingSpinner message="Comparing your skills with this career…" />
      ) : mode === 'job' && jobLoading ? (
        <LoadingSpinner message="Reading the job post and comparing your skills…" />
      ) : (
        report && (
          <>
            <ReportView key={report.report_id} report={report} />
            {mode === 'career' && (
              <StepFooter
                text={
                  report.summary.missing_count + report.summary.partial_count > 0
                    ? 'Get a step-by-step plan to learn these skills, starting with the basics.'
                    : 'You already have every required skill. Your learning plan can help you go deeper.'
                }
                actionLabel="Compare careers"
                target="recommendations"
                onNavigate={onNavigate}
              />
            )}
          </>
        )
      )}

      <DisclaimerBanner />
    </div>
  );
};

export default SkillGapPage;
