import React, { useEffect, useState } from 'react';
import { SlidersHorizontal } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';
import { PageId } from '../Components/Layout/AppShell';
import RoleRecommendationCard from '../Components/Recommendations/RoleRecommendationCard';
import DisclaimerBanner from '../Components/Layout/DisclaimerBanner';
import { DEFAULT_WEIGHTS, FACTORS, FactorWeights, leftOutFactors, pointsWith } from '../utils/recommendations';
import AgentLoader from '../Components/Common/AgentLoader';
import ErrorAlert from '../Components/Common/ErrorAlert';
import EmptyState from '../Components/Common/EmptyState';
import NeedsResume from '../Components/Common/NeedsResume';
import { Button, Card, PageHeader, SelectField } from '../Components/UI/primitives';
import { stepLabel } from '../utils/journey';

interface RecommendationsPageProps {
  onNavigate: (page: PageId) => void;
}

const TOP_SHOWN = 6;

export const RecommendationsPage: React.FC<RecommendationsPageProps> = ({ onNavigate }) => {
  const { profile, hasSkillData, roles, recommendations, loadRecommendations, loading, error, selectedRoleId, roleChosen, careerGoalRoleId, setSelectedRoleId, chooseCareer } = useProfile();
  const needsResume = !!profile && !hasSkillData;
  const [category, setCategory] = useState('all');
  const [showAll, setShowAll] = useState(false); // Phase F5: 29 careers, so the top ones first
  const [showTuning, setShowTuning] = useState(false);
  const [weights, setWeights] = useState<FactorWeights>(DEFAULT_WEIGHTS);

  // Runs once the profile is available (also when the page is opened directly by URL).
  useEffect(() => {
    if (profile && hasSkillData && recommendations.length === 0) loadRecommendations();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [profile?.profile_id, hasSkillData]);

  const tuned = JSON.stringify(weights) !== JSON.stringify(DEFAULT_WEIGHTS);

  // Optional re-ordering by what matters most to the user. A factor without data is left out
  // and the remaining weights are rescaled so they add up to 1 (same maths as the server).
  const ranked = recommendations
    .map((r) => {
      if (!tuned) return r;
      const contributions = pointsWith(r, weights);
      const score = Object.values(contributions).reduce<number>((sum, p) => sum + (p ?? 0), 0);
      return { ...r, contributions, final_score: Math.round(score * 10) / 10 };
    })
    .sort((a, b) => b.final_score - a.final_score || b.skill_match_score - a.skill_match_score)
    .map((r, i) => ({ ...r, rank: i + 1 }));
  const leftOut = leftOutFactors(recommendations);

  const categories = ['all', ...Array.from(new Set(recommendations.map((r) => r.category)))];
  const inField = category === 'all' ? ranked : ranked.filter((r) => r.category === category);
  // The top careers first; the target career always stays in view even when it ranks lower.
  const isTargetRole = (roleId: string) => roleId === selectedRoleId && (roleChosen || roleId === careerGoalRoleId);
  const visible = showAll || inField.length <= TOP_SHOWN
    ? inField
    : inField.filter((r, i) => i < TOP_SHOWN || isTargetRole(r.role_id));

  // Choosing a career completes this step; the learning plan is then built for it.
  const choose = (roleId: string) => {
    chooseCareer(roleId);
    onNavigate('learning');
  };

  const viewGaps = (roleId: string) => {
    setSelectedRoleId(roleId);
    onNavigate('gaps');
  };

  return (
    <div className="flex flex-col gap-8">
      <PageHeader
        eyebrow={stepLabel('recommendations')}
        title="Your career matches"
        description="Careers ranked by how well they fit your skills, background, job demand and interests. Choose the one you want to aim for, and we’ll build your learning plan for it."
        actions={
          <Button variant="secondary" onClick={() => setShowTuning((v) => !v)} aria-expanded={showTuning}>
            <SlidersHorizontal size={16} aria-hidden="true" />
            What matters to you
          </Button>
        }
      />

      {showTuning && (
        <Card>
          <p className="mb-4 text-sm text-fg-muted">
            Move the sliders to change how much each factor counts. This only changes the order on this page.
          </p>
          <div className="grid grid-cols-1 gap-5 sm:grid-cols-2">
            {FACTORS.map(({ key, label }) => (
              <div key={key} className="flex flex-col gap-2">
                <div className="flex justify-between text-sm">
                  <label htmlFor={`w-${key}`} className="font-medium">{label}</label>
                  <span className="text-fg-muted">{Math.round(weights[key] * 100)}</span>
                </div>
                <input
                  id={`w-${key}`}
                  type="range"
                  min={0}
                  max={1}
                  step={0.05}
                  value={weights[key]}
                  onChange={(e) => setWeights({ ...weights, [key]: parseFloat(e.target.value) })}
                  className="w-full accent-accent"
                />
              </div>
            ))}
          </div>
          {tuned && (
            <Button variant="ghost" size="sm" className="mt-4" onClick={() => setWeights(DEFAULT_WEIGHTS)}>
              Reset to default
            </Button>
          )}
        </Card>
      )}

      {categories.length > 2 && !needsResume && recommendations.length > 0 && (
        <div className="flex flex-wrap items-end justify-between gap-3">
          <p className="text-sm text-fg-muted">
            <span className="font-semibold text-fg">{inField.length}</span> {inField.length === 1 ? 'career' : 'careers'} ranked for you
            {category !== 'all' && ` in ${category}`}
          </p>
          <SelectField
            label="Field"
            id="career-field"
            className="w-full sm:w-64"
            value={category}
            onChange={(e) => {
              setCategory(e.target.value);
              setShowAll(false);
            }}
          >
            {categories.map((c) => (
              <option key={c} value={c}>{c === 'all' ? 'All fields' : c}</option>
            ))}
          </SelectField>
        </div>
      )}

      {needsResume && <NeedsResume what="careers that fit you" onNavigate={onNavigate} />}
      {!needsResume && error && <ErrorAlert message={error} onRetry={() => loadRecommendations()} />}

      {needsResume ? null : loading && recommendations.length === 0 ? (
        <AgentLoader message={`Scoring ${roles.length || 'all'} careers against your skills and profile`} agents={['Scoring careers', 'Comparing skills', 'Writing reasons']} />
      ) : visible.length === 0 && !error ? (
        <EmptyState
          title="No career matches yet"
          description="Add some skills first, from your resume or your profile, and we’ll match you to careers."
          actionText="Upload your resume"
          onAction={() => onNavigate('resume')}
        />
      ) : (
        <div className="flex flex-col gap-4">
          {(leftOut.length > 0 || tuned) && (
            <p className="text-sm text-fg-muted">
              {leftOut.length > 0 && `Left out for now: ${leftOut.join(' and ')}. The other factors count a bit more, so each score still adds up to 100. `}
              {tuned && 'Scores and order use your slider settings. '}
              {leftOut.includes('your interests') && (
                <button type="button" onClick={() => onNavigate('profile')} className="font-semibold text-fg underline-offset-2 hover:underline">
                  Add your interests
                </button>
              )}
            </p>
          )}
          {visible.map((r, i) => (
            <RoleRecommendationCard
              key={r.recommendation_id}
              defaultOpen={i === 0}
              recommendation={r}
              isTarget={isTargetRole(r.role_id)}
              onSelectRole={choose}
              onViewGaps={viewGaps}
            />
          ))}
          {inField.length > TOP_SHOWN && (
            <Button variant="secondary" className="self-center" onClick={() => setShowAll((v) => !v)} aria-expanded={showAll}>
              {showAll ? 'Show fewer careers' : `Show all ${inField.length} careers`}
            </Button>
          )}
        </div>
      )}

      <DisclaimerBanner />
    </div>
  );
};

export default RecommendationsPage;
