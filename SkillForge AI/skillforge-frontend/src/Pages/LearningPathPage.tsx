import React, { useEffect } from 'react';
import { useProfile } from '../context/ProfileContext';
import { PageId } from '../Components/Layout/AppShell';
import LearningStepCard from '../Components/LearningPath/LearningStepCard';
import DisclaimerBanner from '../Components/Layout/DisclaimerBanner';
import AgentLoader from '../Components/Common/AgentLoader';
import ErrorAlert from '../Components/Common/ErrorAlert';
import NeedsResume from '../Components/Common/NeedsResume';
import StepFooter from '../Components/Journey/StepFooter';
import { Card, PageHeader, SelectField } from '../Components/UI/primitives';
import { stepLabel } from '../utils/journey';

interface LearningPathPageProps {
  onNavigate: (page: PageId) => void;
}

export const LearningPathPage: React.FC<LearningPathPageProps> = ({ onNavigate }) => {
  const { profile, hasSkillData, roles, selectedRoleId, setSelectedRoleId, learningPath, loadLearningPath, loading, error } = useProfile();
  const needsResume = !!profile && !hasSkillData;

  // Load (or reload) the plan whenever the target role or profile changes.
  useEffect(() => {
    if (profile && hasSkillData && selectedRoleId && (!learningPath || learningPath.role_id !== selectedRoleId)) {
      loadLearningPath(selectedRoleId);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedRoleId, profile?.profile_id, hasSkillData, learningPath === null]);

  const steps = learningPath ? [...learningPath.steps].sort((a, b) => a.step_order - b.step_order) : [];
  const resourceCount = steps.reduce((n, s) => n + s.resources.length, 0);
  const foundations = steps.filter((s) => s.added_as_prerequisite).length;

  return (
    <div className="flex flex-col gap-8">
      <PageHeader
        eyebrow={stepLabel('learning')}
        title="Your learning plan"
        description="Skills to learn in order, so the basics come before the skills that build on them. Each step has resources we checked for relevance."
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

      {needsResume && <NeedsResume what="your learning plan" onNavigate={onNavigate} />}
      {!needsResume && error && <ErrorAlert message={error} onRetry={() => loadLearningPath(selectedRoleId)} />}

      {needsResume ? null : loading && !learningPath ? (
        <AgentLoader message="Building your learning plan" agents={['Ordering skills', 'Adding basics', 'Picking resources']} />
      ) : (
        learningPath && (
          <>
            <Card className="grid grid-cols-2 gap-4 sm:grid-cols-4">
              {[
                { label: 'Total time', value: `${learningPath.total_estimated_weeks} weeks` },
                { label: 'Skills to learn', value: steps.length },
                { label: 'Foundations added', value: foundations },
                { label: 'Resources', value: resourceCount },
              ].map((s) => (
                <div key={s.label}>
                  <p className="text-[13px] font-medium text-fg-muted">{s.label}</p>
                  <p className="text-2xl font-medium tracking-tight">{s.value}</p>
                </div>
              ))}
            </Card>

            {steps.length === 0 ? (
              <p className="text-sm text-fg-muted">You already have every skill this career needs, so there’s nothing to add to your plan.</p>
            ) : (
              <ol aria-label="Learning steps">
                {steps.map((step, i) => (
                  <LearningStepCard key={step.step_id} step={step} isLast={i === steps.length - 1} />
                ))}
              </ol>
            )}

            <StepFooter
              text="That’s every step available now. Check your progress and come back to update your skills as you learn."
              actionLabel="Back to my journey"
              target="dashboard"
              onNavigate={onNavigate}
            />
          </>
        )
      )}

      <DisclaimerBanner />
    </div>
  );
};

export default LearningPathPage;
