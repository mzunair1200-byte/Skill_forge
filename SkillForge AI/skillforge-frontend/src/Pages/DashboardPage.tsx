import React, { useEffect } from 'react';
import { ArrowRight } from 'lucide-react';
import Photo from '../Components/UI/Photo';
import { PHOTOS } from '../utils/photos';
import { useProfile } from '../context/ProfileContext';
import { PageId } from '../Components/Layout/AppShell';
import JourneySteps from '../Components/Journey/JourneySteps';
import RoleRecommendationCard from '../Components/Recommendations/RoleRecommendationCard';
import LoadingSpinner from '../Components/Common/LoadingSpinner';
import DisclaimerBanner from '../Components/Layout/DisclaimerBanner';
import ExampleDataNote from '../Components/Common/ExampleDataNote';
import { isUnbuiltModule } from '../API_Client/client';
import { Badge, Card, SectionTitle } from '../Components/UI/primitives';
import { buttonClass } from '../utils/ui';
import { completedSteps, nextStep, TOTAL_STEPS } from '../utils/journey';
import { GAP_STATUS, PRIORITY } from '../utils/labels';

interface DashboardPageProps {
  onNavigate: (page: PageId) => void;
}

/** The guided journey: progress through the five steps, the next step, and key numbers. */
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

  const stats = [
    { label: 'Resume score', value: atsResult ? `${atsResult.total_score} / 100` : null, link: atsResult ? 'See how to improve' : 'Upload resume', page: 'resume' as PageId },
    { label: 'Role match', value: summary ? `${Math.round(summary.match_percentage)}%` : null, link: 'See skill gaps', page: 'gaps' as PageId },
    { label: isUnbuiltModule('recommendations') ? 'Top career fit (example)' : 'Top career fit', value: recommendations[0] ? `${Math.round(recommendations[0].final_score)}%` : null, link: 'Compare careers', page: 'recommendations' as PageId },
    { label: 'Learning plan', value: learningPath ? `${learningPath.total_estimated_weeks} weeks` : null, link: learningPath ? 'View plan' : 'Create plan', page: 'learning' as PageId },
  ];

  return (
    <div className="flex flex-col gap-8">
      <header>
        <p className="mb-3 text-sm text-fg-muted">
          {selectedRole ? `Your path to ${selectedRole.title}` : 'Your career journey'}
        </p>
        <h1 className="text-3xl font-medium tracking-tight sm:text-[2.75rem] sm:leading-[1.1]">
          {done.size === 0 ? 'Let’s get started' : done.size === TOTAL_STEPS ? 'You’ve completed every step' : `You’re ${done.size} of ${TOTAL_STEPS} steps in`}
        </h1>
      </header>

      <JourneySteps done={done} current={next?.number ?? null} onNavigate={onNavigate} notes={notes} />

      {next ? (
        <section className="relative isolate overflow-hidden rounded-3xl bg-zinc-900 text-white">
          <Photo photo={PHOTOS.forestPath} width={1600} decorative eager className="absolute inset-0 -z-10" />
          <div className="absolute inset-0 -z-10 bg-gradient-to-r from-zinc-950/90 via-zinc-950/60 to-zinc-950/10" aria-hidden="true" />
          <div className="flex min-h-72 flex-col justify-end gap-6 p-6 sm:p-10">
            <div className="max-w-xl">
              <p className="text-sm text-zinc-300">Next step, {next.number} of {TOTAL_STEPS}</p>
              <h2 className="mt-2 text-3xl font-normal tracking-tight sm:text-4xl">{next.action}</h2>
              <p className="mt-3 text-[15px] leading-relaxed text-zinc-200">
                {next.number === 2 && flagged > 0
                  ? `${flagged} of the skills we found need a quick check before we use them.`
                  : next.number === 5 && gapsLeft
                  ? `You have ${gapsLeft} skills to work on for ${selectedRole?.title ?? 'your target career'}. We’ll order them so the basics come first.`
                  : next.why}
              </p>
            </div>
            <button type="button" onClick={() => onNavigate(next.page)} className={buttonClass('inverse', 'lg', 'self-start !bg-white !text-zinc-900')}>
              {next.action}
              <ArrowRight size={18} aria-hidden="true" />
            </button>
          </div>
        </section>
      ) : (
        <section className="relative isolate overflow-hidden rounded-3xl bg-zinc-900 text-white">
          <Photo photo={PHOTOS.ridges} width={1600} decorative className="absolute inset-0 -z-10" />
          <div className="absolute inset-0 -z-10 bg-zinc-950/60" aria-hidden="true" />
          <div className="p-6 sm:p-10">
            <h2 className="text-3xl font-normal tracking-tight">Your plan is ready.</h2>
            <p className="mt-2 max-w-lg text-zinc-200">Keep following your learning plan and come back to update your skills as you go.</p>
          </div>
        </section>
      )}

      <section aria-label="Your numbers" className="grid grid-cols-2 gap-x-6 gap-y-8 lg:grid-cols-4">
        {stats.map((s) => (
          <div key={s.label} className="flex flex-col gap-2 border-t border-line pt-4">
            <span className="text-[13px] text-fg-muted">{s.label}</span>
            {s.value ? (
              <span className="text-3xl font-medium tracking-tight sm:text-4xl">{s.value}</span>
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
          <ExampleDataNote module="recommendations" compact />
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
