import React, { useState } from 'react';
import { Check } from 'lucide-react';
import { useProfile } from '../../context/ProfileContext';
import type { PageId } from '../Layout/AppShell';
import ErrorAlert from '../Common/ErrorAlert';
import { Card, SelectField } from '../UI/primitives';

interface CareerGoalCardProps {
  onNavigate: (page: PageId) => void;
}

/**
 * "Which career are you aiming for?" asked right after the resume analysis. The answer is the career goal and the
 * target career for Skill gaps and the Learning plan (user decision 2026-12-03: the plan follows what the user says).
 */
export const CareerGoalCard: React.FC<CareerGoalCardProps> = ({ onNavigate }) => {
  const { roles, careerGoalRoleId, saveCareerGoal } = useProfile();
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const goal = roles.find((r) => r.role_id === careerGoalRoleId);

  const change = async (roleId: string) => {
    setSaving(true);
    setSaved(false);
    setError(null);
    try {
      await saveCareerGoal(roleId);
      setSaved(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Your career goal could not be saved.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <Card className="flex flex-col gap-3">
      <div className="flex flex-col gap-x-8 gap-y-3 lg:flex-row lg:items-end lg:justify-between">
        <div className="max-w-xl">
          <h2 className="text-lg font-medium tracking-tight">Which career are you aiming for?</h2>
          <p className="mt-1 text-sm text-fg-muted">
            We’ll check your skills against it and build your learning plan for it. You can change it any time.
          </p>
        </div>
        <div className="flex flex-wrap items-end gap-x-5 gap-y-3">
          <SelectField
            label="Career goal"
            id="resume-career-goal"
            className="w-full sm:w-80"
            value={careerGoalRoleId}
            disabled={saving || roles.length === 0}
            onChange={(e) => void change(e.target.value)}
          >
            <option value="">Not sure yet</option>
            {roles.map((r) => (
              <option key={r.role_id} value={r.role_id}>{r.title}</option>
            ))}
          </SelectField>
          {!careerGoalRoleId && (
            <button type="button" onClick={() => onNavigate('recommendations')} className="pb-2.5 text-sm font-semibold underline-offset-2 hover:underline">
              Not sure? See which careers fit you
            </button>
          )}
        </div>
      </div>
      {saved && (
        <p role="status" className="flex items-center gap-1.5 text-sm text-success">
          <Check size={16} aria-hidden="true" />
          {goal ? `Saved. Your skill gaps and learning plan will be for ${goal.title}.` : 'Saved. Compare careers when you’re ready.'}
        </p>
      )}
      {error && <ErrorAlert title="Not saved" message={error} />}
    </Card>
  );
};

export default CareerGoalCard;
