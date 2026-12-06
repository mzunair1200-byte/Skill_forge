import React, { useEffect } from 'react';
import { ArrowRight } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';
import { PageId } from '../Components/Layout/AppShell';
import JourneySteps from '../Components/Journey/JourneySteps';
import RoleRecommendationCard from '../Components/Recommendations/RoleRecommendationCard';
import LoadingSpinner from '../Components/Common/LoadingSpinner';
import DisclaimerBanner from '../Components/Layout/DisclaimerBanner';
import { Badge, Card, CountUp, SectionTitle } from '../Components/UI/primitives';
import { buttonClass } from '../utils/ui';
import { completedSteps, nextStep, TOTAL_STEPS } from '../utils/journey';
import { GAP_STATUS, PRIORITY } from '../utils/labels';

interface DashboardPageProps {
  onNavigate: (page: PageId) => void;
}

/** The guided journey: progress through the steps available now, the next step, and key numbers. */
export const DashboardPage: React.FC<DashboardPageProps> = ({ onNavigate }) => {
  const state = useProfile();
  const { profile, hasSkillData, skills, atsResult, selectedRole, selectedRoleId, skillGapReport, recommendations, learningPath, loading, loadSkillGap, loadRecommendations } = state;

  // Load the gap report and recommendations so the numbers here are real results.
  useEffect(() => {
    if (profile && hasSkillData && selectedRoleId && (!skillGapReport || skillGapReport.role_id !== selectedRoleId)) {
      loadSkillGap(selectedRoleId);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [profile?.profile_id, hasSkillData, selectedRoleId, skillGapReport === null]);

  useEffect(() => {
    if (profile && hasSkillData && recommendations.length === 0) {
      loadRecommendations();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [profile?.profile_id, hasSkillData]);

  if (loading && !profile) {
    return <LoadingSpinner message="Loading your journey…" />;
  }

  const done = completedSteps(state);
  const next = nextStep(done);
  const flagged = skills.filter((s) => !s.confirmed_by_user).length;
  const summary = skillGapReport?.summary;
  const gapsLeft = summary ? summary.missing_count + summary.partial_count : undefined;

  const notes: Record<number, string> = {};
  if (atsResult) notes[1] = `Score ${atsResult.total_score} / 100`;
  if (skills.length) notes[2] = flagged ? `${flagged} to review` : `${skills.length} skills confirmed`;
  if (gapsLeft !== undefined) notes[3] = `${gapsLeft} skills to learn`;
  if (done.has(4) && selectedRole) notes[4] = selectedRole.title;
  if (learningPath && done.has(5)) notes[5] = `${learningPath.total_estimated_weeks}-week plan`;

  const topGaps = (skillGapReport?.items ?? [])
    .filter((i) => i.status !== 'matched')
    .sort((a, b) => b.priority_score - a.priority_score)
    .slice(0, 4);

  // Shown when every step is done: the first three skills of the learning plan.
  const upNext = (learningPath?.steps ?? []).slice().sort((a, b) => a.step_order - b.step_order).slice(0, 3);

  const stats = [
    { label: 'Resume score', value: atsResult ? atsResult.total_score : null, suffix: ' / 100', link: atsResult ? 'See how to improve' : 'Upload resume', page: 'resume' as PageId },
    { label: 'Role match', value: summary ? summary.match_percentage : null, suffix: '%', link: 'See skill gaps', page: 'gaps' as PageId },
    { label: 'Top career fit', value: recommendations[0] ? recommendations[0].final_score : null, suffix: '%', link: 'Compare careers', page: 'recommendations' as PageId },
    { label: 'Learning plan', value: learningPath ? learningPath.total_estimated_weeks : null, suffix: ' weeks', link: learningPath ? 'View plan' : 'Create plan', page: 'learning' as PageId },
  ];

  return (
    <div className="flex flex-col gap-8">
      <header>
        <p className="mb-2 text-sm text-fg-muted">
          {selectedRole ? `Your path to ${selectedRole.title}` : 'Your career journey'}
        </p>
        <h1 className="text-3xl font-medium tracking-tight sm:text-[2.25rem] sm:leading-[1.15]">
          {done.size === 0 ? 'Let’s get started' : done.size === TOTAL_STEPS ? 'You’ve completed every step' : `You’re ${done.size} of ${TOTAL_STEPS} steps in`}
        </h1>
      </header>

      <JourneySteps done={done} current={next?.number ?? null} onNavigate={onNavigate} notes={notes} />

      {/* Phase F1: no big photo cards (they took half the screen to say one sentence). The next step is a compact
          card; once every step is done the card shows the first skills of the learning plan instead. */}
      {next ? (
        <section aria-labelledby="next-step-title" className="relative overflow-hidden rounded-2xl border border-line bg-surface">
          <span className="absolute inset-y-0 left-0 w-1 bg-accent" aria-hidden="true" />
          <div className="flex flex-col gap-4 p-5 pl-6 sm:p-6 sm:pl-7 md:flex-row md:items-center md:justify-between">
            <div className="max-w-2xl">
              <p className="text-[13px] text-fg-muted">Next step, {next.number} of {TOTAL_STEPS}</p>
              <h2 id="next-step-title" className="mt-1 text-2xl font-medium tracking-tight">{next.action}</h2>
              <p className="mt-1.5 text-sm leading-relaxed text-fg-muted">
                {next.number === 2 && flagged > 0
                  ? `${flagged} of the skills we found need a quick check before we use them.`
                  : next.number === 5 && gapsLeft
                  ? `You have ${gapsLeft} skills to work on for ${selectedRole?.title ?? 'your target career'}. We’ll order them so the basics come first.`
                  : next.why}
              </p>
            </div>
            <button type="button" onClick={() => onNavigate(next.page)} className={buttonClass('primary', 'md', 'shrink-0 self-start md:self-auto')}>
              {next.action}
              <ArrowRight size={16} aria-hidden="true" />
            </button>
          </div>
        </section>
      ) : (
        <section aria-labelledby="plan-next-title" className="rounded-2xl border border-line bg-surface p-5 sm:p-6">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <p className="text-[13px] text-fg-muted">Every step done. Keep going with your plan.</p>
              <h2 id="plan-next-title" className="mt-1 text-2xl font-medium tracking-tight">Up next in your learning plan</h2>
            </div>
            <button type="button" onClick={() => onNavigate('learning')} className={buttonClass('secondary', 'sm')}>
              Open learning plan
              <ArrowRight size={16} aria-hidden="true" />
            </button>
          </div>
          {upNext.length > 0 ? (
            <ol className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-3">
              {upNext.map((step) => (
                <li key={step.step_id} className="flex flex-col gap-1 rounded-xl border border-line p-4">
                  <span className="text-[12px] tabular-nums text-fg-subtle">
                    {String(step.step_order).padStart(2, '0')} · about {step.estimated_duration_weeks} {step.estimated_duration_weeks === 1 ? 'week' : 'weeks'}
                  </span>
                  <span className="text-sm font-semibold">{step.skill_name}</span>
                  {step.resources[0] ? (
                    <a href={step.resources[0].url} target="_blank" rel="noreferrer" className="mt-auto truncate pt-1 text-[13px] text-fg-muted underline-offset-2 hover:text-fg hover:underline">
                      Start with: {step.resources[0].title}
                    </a>
                  ) : (
                    <span className="mt-auto pt-1 text-[13px] text-fg-muted">No resource yet</span>
                  )}
                </li>
              ))}
            </ol>
          ) : (
            <p className="mt-3 text-sm text-fg-muted">You have every skill this career needs. Come back and update your skills as you learn more.</p>
          )}
        </section>
      )}

      <section aria-label="Your numbers" className="grid grid-cols-2 gap-x-6 gap-y-8 lg:grid-cols-4">
        {stats.map((s) => (
          <div key={s.label} className="flex flex-col gap-2 border-t border-line pt-4">
            <span className="text-[13px] text-fg-muted">{s.label}</span>
            {s.value !== null ? (
              <CountUp className="text-3xl font-medium tracking-tight tabular-nums sm:text-4xl" value={s.value} suffix={s.suffix} />
            ) : (
              <span className="flex min-h-9 items-end text-lg text-fg-subtle sm:min-h-10">Not yet</span>
            )}
            <button type="button" onClick={() => onNavigate(s.page)} className="mt-auto self-start text-left text-[13px] font-semibold underline-offset-2 hover:underline">
              {s.link}
            </button>
          </div>
        ))}
      </section>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Card>
          <SectionTitle
            title="Skills to work on next"
            action={
              <button type="button" onClick={() => onNavigate('gaps')} className="text-sm font-semibold underline-offset-2 hover:underline">
                See all
              </button>
            }
          />
          {topGaps.length === 0 ? (
            <p className="text-sm text-fg-muted">{skillGapReport ? 'No gaps for this career. You have every required skill.' : 'Your skill gaps will show here.'}</p>
          ) : (
            <ul>
              {topGaps.map((g) => (
                <li key={g.item_id} className="flex items-center gap-3 border-t border-line py-3 first:border-t-0">
                  <span className="flex-1 text-sm font-medium">{g.skill_name}</span>
                  <Badge tone={GAP_STATUS[g.status].tone}>{GAP_STATUS[g.status].label}</Badge>
                  <span className="hidden w-28 text-right text-[13px] text-fg-muted sm:block">{PRIORITY[g.priority].label}</span>
                </li>
              ))}
            </ul>
          )}
        </Card>

        <Card>
          <SectionTitle
            title="Best-fit careers"
            action={
              <button type="button" onClick={() => onNavigate('recommendations')} className="text-sm font-semibold underline-offset-2 hover:underline">
                Compare
              </button>
            }
          />
          {recommendations.length === 0 ? (
            <p className="text-sm text-fg-muted">Your career matches will show here.</p>
          ) : (
            <div className="divide-y divide-line">
              {recommendations.slice(0, 3).map((r) => (
                <RoleRecommendationCard key={r.recommendation_id} recommendation={r} compact onSelectRole={() => {}} onViewGaps={() => {}} />
              ))}
            </div>
          )}
        </Card>
      </div>

      <DisclaimerBanner />
    </div>
  );
};

export default DashboardPage;
