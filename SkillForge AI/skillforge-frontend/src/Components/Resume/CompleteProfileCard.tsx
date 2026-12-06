import React, { useState } from 'react';
import { Check, X } from 'lucide-react';
import { useProfile } from '../../context/ProfileContext';
import type { PageId } from '../Layout/AppShell';
import type { ExperienceLevel, Profile } from '../../API_Client/types';
import ErrorAlert from '../Common/ErrorAlert';
import { Button, Card, SelectField } from '../UI/primitives';
import { inputClass } from '../../utils/ui';

interface CompleteProfileCardProps {
  onNavigate: (page: PageId) => void;
}

const EXPERIENCE_LEVEL_OPTIONS: Array<[ExperienceLevel, string]> = [
  ['student', 'Student'],
  ['fresh_graduate', 'Fresh graduate'],
  ['1_3_years', '1 to 3 years of work'],
  ['3_plus_years', 'More than 3 years of work'],
];

type Field = 'career_goal' | 'experience_level' | 'academic_background' | 'interests';

/** The questions still open for this profile (the resume already answers some, e.g. the education background). */
function missingFields(profile: Profile): Field[] {
  const out: Field[] = [];
  if (!profile.career_goal.trim()) out.push('career_goal');
  if (!profile.experience_level) out.push('experience_level');
  if (!profile.academic_background.trim()) out.push('academic_background');
  if (!profile.interests.length) out.push('interests');
  return out;
}

/**
 * "Complete your profile" (Phase F4b): shown after the resume analysis and asks only for what is still missing:
 * career goal, student / graduate, education background, interests. Replaces the single career-goal question
 * (Phase E5): the goal is still the target career for Skill gaps and the Learning plan.
 */
export const CompleteProfileCard: React.FC<CompleteProfileCardProps> = ({ onNavigate }) => {
  const { profile, roles, careerGoalRoleId, saveCareerGoal, updateProfileInfo } = useProfile();
  // Which questions to ask is decided once, so a field doesn't vanish while the user is answering it.
  const [asked] = useState<Field[]>(() => (profile ? missingFields(profile) : []));
  const [goalId, setGoalId] = useState(careerGoalRoleId);
  const [level, setLevel] = useState<ExperienceLevel>(profile?.experience_level ?? '');
  const [background, setBackground] = useState(profile?.academic_background ?? '');
  const [interests, setInterests] = useState('');
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [dismissed, setDismissed] = useState(false);

  if (!profile || dismissed) return null;

  const goal = roles.find((r) => r.role_id === careerGoalRoleId);
  if (asked.length === 0) {
    // Nothing to ask: one line with the target career and where to change things.
    return (
      <Card className="flex flex-wrap items-center justify-between gap-3 py-4">
        <p className="text-sm">
          <span className="text-fg-muted">Your profile is complete.</span>{' '}
          {goal ? <>Target career: <span className="font-semibold">{goal.title}</span>.</> : 'No target career yet.'}
        </p>
        <button type="button" onClick={() => onNavigate('profile')} className="text-sm font-semibold underline-offset-2 hover:underline">
          Change on the Skills page
        </button>
      </Card>
    );
  }

  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    try {
      const updates: Partial<Profile> = {};
      if (asked.includes('experience_level') && level) updates.experience_level = level;
      if (asked.includes('academic_background') && background.trim()) updates.academic_background = background.trim();
      if (asked.includes('interests')) {
        const list = [...new Set(interests.split(',').map((i) => i.trim()).filter(Boolean))].slice(0, 20);
        if (list.length) updates.interests = list;
      }
      if (Object.keys(updates).length) await updateProfileInfo(updates);
      if (asked.includes('career_goal') && goalId) await saveCareerGoal(goalId); // also the target career
      setSaved(true);
    } catch (err) {
      setError(err instanceof Error && err.message ? err.message : 'Your answers could not be saved.');
    } finally {
      setSaving(false);
    }
  };

  if (saved) {
    const target = roles.find((r) => r.role_id === goalId);
    return (
      <Card className="flex flex-wrap items-center justify-between gap-3 py-4">
        <p role="status" className="flex items-center gap-1.5 text-sm text-success">
          <Check size={16} aria-hidden="true" />
          {target ? `Saved. Your skill gaps and learning plan will be for ${target.title}.` : 'Saved. Thanks, your career matches will use this.'}
        </p>
        <button type="button" onClick={() => setDismissed(true)} aria-label="Close" className="flex h-8 w-8 items-center justify-center rounded-full text-fg-muted hover:bg-subtle">
          <X size={16} aria-hidden="true" />
        </button>
      </Card>
    );
  }

  return (
    <Card>
      <h2 className="text-lg font-medium tracking-tight">Complete your profile</h2>
      <p className="mt-1 text-sm text-fg-muted">
        {asked.length === 1 ? 'One question' : `${asked.length} quick questions`} your resume didn’t answer. They help us match careers to you.
        Everything is optional and you can change it later on the Skills page.
      </p>
      <form onSubmit={save} className="mt-5 flex flex-col gap-4">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {asked.includes('career_goal') && (
            <div className="flex flex-col gap-1.5">
              <SelectField label="Which career are you aiming for?" id="resume-career-goal" value={goalId} onChange={(e) => setGoalId(e.target.value)} disabled={roles.length === 0}>
                <option value="">Not sure yet</option>
                {roles.map((r) => (
                  <option key={r.role_id} value={r.role_id}>{r.title}</option>
                ))}
              </SelectField>
              {!goalId && (
                <button type="button" onClick={() => onNavigate('recommendations')} className="self-start text-[13px] font-semibold underline-offset-2 hover:underline">
                  Not sure? See which careers fit you
                </button>
              )}
            </div>
          )}
          {asked.includes('experience_level') && (
            <fieldset className="flex flex-col gap-1.5">
              <legend className="mb-1.5 text-sm font-medium">Where are you right now?</legend>
              <div className="flex flex-wrap gap-1.5">
                {EXPERIENCE_LEVEL_OPTIONS.map(([value, label]) => (
                  <button
                    key={value}
                    type="button"
                    aria-pressed={level === value}
                    onClick={() => setLevel(level === value ? '' : value)}
                    className={level === value
                      ? 'h-9 rounded-full bg-primary px-3.5 text-sm font-medium text-primary-fg'
                      : 'h-9 rounded-full border border-line px-3.5 text-sm text-fg-muted hover:bg-subtle'}
                  >
                    {label}
                  </button>
                ))}
              </div>
            </fieldset>
          )}
          {asked.includes('academic_background') && (
            <div className="flex flex-col gap-1.5">
              <label htmlFor="complete-background" className="text-sm font-medium">Your education</label>
              <input id="complete-background" className={inputClass} value={background} maxLength={500}
                onChange={(e) => setBackground(e.target.value)} placeholder="e.g. BS Computer Science, 3rd year" />
            </div>
          )}
          {asked.includes('interests') && (
            <div className="flex flex-col gap-1.5">
              <label htmlFor="complete-interests" className="text-sm font-medium">
                What do you enjoy? <span className="font-normal text-fg-subtle">(separate with commas)</span>
              </label>
              <input id="complete-interests" className={inputClass} value={interests} maxLength={300}
                onChange={(e) => setInterests(e.target.value)} placeholder="e.g. web apps, data, games, design" />
            </div>
          )}
        </div>
        {error && <ErrorAlert title="Not saved" message={error} />}
        <div className="flex flex-wrap items-center gap-3">
          <Button type="submit" disabled={saving}>{saving ? 'Saving…' : 'Save'}</Button>
          <button type="button" onClick={() => setDismissed(true)} className="text-sm text-fg-muted underline-offset-2 hover:underline">
            Skip for now
          </button>
        </div>
      </form>
    </Card>
  );
};

export default CompleteProfileCard;
