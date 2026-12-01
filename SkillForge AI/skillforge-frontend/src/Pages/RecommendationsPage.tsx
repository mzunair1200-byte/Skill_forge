import React, { useEffect, useState } from 'react';
import { SlidersHorizontal } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';
import { PageId } from '../Components/Layout/AppShell';
import RoleRecommendationCard from '../Components/Recommendations/RoleRecommendationCard';
import DisclaimerBanner from '../Components/Layout/DisclaimerBanner';
import ExampleDataNote from '../Components/Common/ExampleDataNote';
import LoadingSpinner from '../Components/Common/LoadingSpinner';
import ErrorAlert from '../Components/Common/ErrorAlert';
import EmptyState from '../Components/Common/EmptyState';
import NeedsResume from '../Components/Common/NeedsResume';
import { Button, Card, PageHeader } from '../Components/UI/primitives';
import { cx } from '../utils/ui';
import { stepLabel } from '../utils/journey';

interface RecommendationsPageProps {
  onNavigate: (page: PageId) => void;
}

type FactorKey = 'skills' | 'background' | 'demand' | 'interests';

const FACTOR_LABELS: Record<FactorKey, string> = {
  skills: 'Skills you have',
  background: 'Similar background',
  demand: 'Job demand',
  interests: 'Your interests',
};

const DEFAULT_WEIGHTS: Record<FactorKey, number> = { skills: 0.4, background: 0.3, demand: 0.2, interests: 0.1 };

export const RecommendationsPage: React.FC<RecommendationsPageProps> = ({ onNavigate }) => {
  const { profile, hasSkillData, recommendations, loadRecommendations, loading, error, selectedRoleId, roleChosen, setSelectedRoleId, chooseCareer } = useProfile();
  const needsResume = !!profile && !hasSkillData;
  const [category, setCategory] = useState('all');
  const [showTuning, setShowTuning] = useState(false);
  const [weights, setWeights] = useState(DEFAULT_WEIGHTS);

  // Runs once the profile is available (also when the page is opened directly by URL).
  useEffect(() => {
    if (profile && hasSkillData && recommendations.length === 0) loadRecommendations();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [profile?.profile_id, hasSkillData]);

  const tuned = JSON.stringify(weights) !== JSON.stringify(DEFAULT_WEIGHTS);

  // Optional re-ordering by what matters most to the user. A factor without data is left out
  // and the remaining weights are rescaled so they add up to 1.
  const ranked = recommendations
    .map((r) => {
      const parts: Array<[number, number | null]> = [
        [weights.skills, r.skill_match_score],
        [weights.background, r.semantic_score],
        [weights.demand, r.demand_score],
        [weights.interests, r.interest_score],
      ];
      const used = parts.filter(([, v]) => v !== null) as Array<[number, number]>;
      const total = used.reduce((sum, [w]) => sum + w, 0);
      const score = tuned && total > 0 ? used.reduce((sum, [w, v]) => sum + (w / total) * v, 0) : r.final_score;
      return { ...r, final_score: Math.round(score * 10) / 10 };
    })
    .sort((a, b) => b.final_score - a.final_score)
    .map((r, i) => ({ ...r, rank: i + 1 }));

  const categories = ['all', ...Array.from(new Set(recommendations.map((r) => r.category)))];
  const visible = category === 'all' ? ranked : ranked.filter((r) => r.category === category);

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

      <ExampleDataNote module="recommendations" />

      {showTuning && (
        <Card>
          <p className="mb-4 text-sm text-fg-muted">
            Move the sliders to change how much each factor counts. This only changes the order on this page.
          </p>
          <div className="grid grid-cols-1 gap-5 sm:grid-cols-2">
            {(Object.keys(FACTOR_LABELS) as FactorKey[]).map((key) => (
              <div key={key} className="flex flex-col gap-2">
                <div className="flex justify-between text-sm">
                  <label htmlFor={`w-${key}`} className="font-medium">{FACTOR_LABELS[key]}</label>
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
                  className="w-full"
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

      {categories.length > 2 && (
        <div role="group" aria-label="Filter by field" className="flex flex-wrap gap-1.5">
          {categories.map((c) => (
            <button
              key={c}
              type="button"
              aria-pressed={category === c}
              onClick={() => setCategory(c)}
              className={cx(
                'h-9 rounded-full px-3.5 text-sm font-medium transition-colors',
                category === c ? 'bg-primary text-primary-fg' : 'border border-line text-fg-muted hover:bg-subtle'
              )}
            >
              {c === 'all' ? 'All fields' : c}
            </button>
          ))}
        </div>
      )}

      {needsResume && <NeedsResume what="careers that fit you" onNavigate={onNavigate} />}
      {!needsResume && error && <ErrorAlert message={error} onRetry={() => loadRecommendations()} />}

      {needsResume ? null : loading && recommendations.length === 0 ? (
        <LoadingSpinner message="Finding careers that fit you…" />
      ) : visible.length === 0 && !error ? (
        <EmptyState
          title="No career matches yet"
          description="Add some skills first, from your resume or your profile, and we’ll match you to careers."
          actionText="Upload your resume"
          onAction={() => onNavigate('resume')}
        />
      ) : (
        <div className="flex flex-col gap-4">
          {visible.map((r) => (
            <RoleRecommendationCard
              key={r.recommendation_id}
              recommendation={r}
              isTarget={roleChosen && r.role_id === selectedRoleId}
              onSelectRole={choose}
              onViewGaps={viewGaps}
            />
          ))}
        </div>
      )}

      <DisclaimerBanner />
    </div>
  );
};

export default RecommendationsPage;
