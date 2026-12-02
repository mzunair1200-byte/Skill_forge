import React, { useEffect, useState } from 'react';
import { Check, X } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';
import { PageId } from '../Components/Layout/AppShell';
import ErrorAlert from '../Components/Common/ErrorAlert';
import SkillReviewList from '../Components/Resume/SkillReviewList';
import StepFooter from '../Components/Journey/StepFooter';
import { Badge, Button, Card, PageHeader, SectionTitle } from '../Components/UI/primitives';
import { inputClass } from '../utils/ui';
import { stepLabel } from '../utils/journey';

interface ProfilePageProps {
  onNavigate: (page: PageId) => void;
}

const EXPERIENCE_TYPE: Record<string, string> = {
  job: 'Job',
  internship: 'Internship',
  freelance: 'Freelance',
  research: 'Research',
};

export const ProfilePage: React.FC<ProfilePageProps> = ({ onNavigate }) => {
  const { profile, skills, education, experience, projects, updateProfileInfo, addSkill, confirmSkill, editSkill, discardSkill, resetAll, account, isGuest, deleteAccount } =
    useProfile();

  const [careerGoal, setCareerGoal] = useState(profile?.career_goal || '');
  const [background, setBackground] = useState(profile?.academic_background || '');
  const [interests, setInterests] = useState<string[]>(profile?.interests || []);
  const [interestInput, setInterestInput] = useState('');
  const [saved, setSaved] = useState(false);
  const [saveError, setSaveError] = useState<string | null>(null);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [confirmAccountDelete, setConfirmAccountDelete] = useState(false);
  const [deletingAccount, setDeletingAccount] = useState(false);
  const [accountDeleteError, setAccountDeleteError] = useState<string | null>(null);

  const handleDeleteAccount = async () => {
    setDeletingAccount(true);
    setAccountDeleteError(null);
    try {
      await deleteAccount(); // goes to the landing page when done
    } catch (err) {
      setAccountDeleteError(err instanceof Error ? err.message : 'Your account could not be deleted. Please try again.');
      setDeletingAccount(false);
    }
  };

  // Fill the form once the profile has loaded (e.g. when this page is opened directly by URL),
  // so saving never overwrites the stored profile with empty fields.
  useEffect(() => {
    if (!profile) return;
    // eslint-disable-next-line react/set-state-in-effect -- one-time sync when the profile arrives
    setCareerGoal(profile.career_goal || '');
    setBackground(profile.academic_background || '');
    setInterests(profile.interests || []);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [profile?.profile_id]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!profile) return;
    try {
      await updateProfileInfo({ career_goal: careerGoal.trim(), academic_background: background.trim(), interests });
      setSaveError(null);
      setSaved(true);
      setTimeout(() => setSaved(false), 3000);
    } catch (err) {
      setSaveError(err instanceof Error ? err.message : 'Your changes could not be saved.');
    }
  };

  const addInterest = () => {
    const value = interestInput.trim();
    if (value && !interests.some((i) => i.toLowerCase() === value.toLowerCase())) {
      setInterests([...interests, value]);
    }
    setInterestInput('');
  };

  const flagged = skills.filter((s) => !s.confirmed_by_user).length;

  return (
    <div className="flex flex-col gap-8">
      <PageHeader
        eyebrow={stepLabel('profile')}
        title="Your profile and skills"
        description="Everything here is optional, but the more we know, the better your career matches and learning plan will be."
      />

      <SkillReviewList skills={skills} onConfirm={confirmSkill} onEdit={editSkill} onDiscard={discardSkill} onAddSkill={addSkill} />

      <Card>
        <SectionTitle title="About you" description="Used to suggest careers that fit what you want." />
        <form onSubmit={handleSave} className="flex flex-col gap-5">
          <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
            <div className="flex flex-col gap-1.5">
              <label htmlFor="career-goal" className="text-sm font-medium">Career goal</label>
              <input
                id="career-goal"
                value={careerGoal}
                onChange={(e) => setCareerGoal(e.target.value)}
                placeholder="e.g. Machine Learning Engineer"
                className={inputClass}
              />
            </div>
            <div className="flex flex-col gap-1.5">
              <label htmlFor="background" className="text-sm font-medium">Education background</label>
              <input
                id="background"
                value={background}
                onChange={(e) => setBackground(e.target.value)}
                placeholder="e.g. BS Computer Science, 3rd year"
                className={inputClass}
              />
            </div>
          </div>

          <div className="flex flex-col gap-1.5">
            <label htmlFor="interest" className="text-sm font-medium">Interests</label>
            <div className="flex gap-2">
              <input
                id="interest"
                value={interestInput}
                onChange={(e) => setInterestInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter') {
                    e.preventDefault();
                    addInterest();
                  }
                }}
                placeholder="e.g. Computer vision"
                className={inputClass}
              />
              <Button variant="secondary" onClick={addInterest}>Add</Button>
            </div>
            {interests.length > 0 && (
              <ul className="mt-1 flex flex-wrap gap-2" aria-label="Your interests">
                {interests.map((i) => (
                  <li key={i} className="flex items-center gap-1 rounded-full bg-subtle py-1 pl-3 pr-1 text-sm">
                    {i}
                    <button
                      type="button"
                      onClick={() => setInterests(interests.filter((x) => x !== i))}
                      aria-label={`Remove ${i}`}
                      className="flex h-6 w-6 items-center justify-center rounded-full text-fg-muted hover:bg-line hover:text-fg"
                    >
                      <X size={13} aria-hidden="true" />
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>

          {saveError && <ErrorAlert title="Not saved" message={saveError} />}

          <div className="flex items-center gap-3">
            <Button type="submit">Save changes</Button>
            {saved && (
              <span role="status" className="flex items-center gap-1 text-sm font-medium text-success">
                <Check size={16} aria-hidden="true" /> Saved
              </span>
            )}
          </div>
        </form>
      </Card>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Card>
          <SectionTitle title="Experience" description="Found in your resume." />
          {experience.length === 0 ? (
            <p className="text-sm text-fg-muted">No experience found yet.</p>
          ) : (
            <ul className="flex flex-col gap-4">
              {experience.map((x) => (
                <li key={x.experience_id}>
                  <div className="flex flex-wrap items-center gap-2">
                    <p className="text-sm font-semibold">{x.title}</p>
                    <Badge>{EXPERIENCE_TYPE[x.type] ?? x.type}</Badge>
                  </div>
                  <p className="text-[13px] text-fg-muted">
                    {x.organization} · {x.start_date} to {x.end_date || 'present'}
                  </p>
                  <p className="mt-1 text-sm text-fg-muted">{x.description}</p>
                </li>
              ))}
            </ul>
          )}
        </Card>

        <Card>
          <SectionTitle title="Education" description="Found in your resume." />
          {education.length === 0 ? (
            <p className="text-sm text-fg-muted">No education found yet.</p>
          ) : (
            <ul className="flex flex-col gap-4">
              {education.map((ed) => (
                <li key={ed.education_id}>
                  <p className="text-sm font-semibold">{ed.degree} in {ed.field}</p>
                  <p className="text-[13px] text-fg-muted">
                    {ed.institution} · {ed.start_year} to {ed.end_year ?? 'present'}
                  </p>
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>

      <Card>
        <SectionTitle title="Projects" description="Projects help us judge your practical experience." />
        {projects.length === 0 ? (
          <p className="text-sm text-fg-muted">No projects found yet.</p>
        ) : (
          <ul className="grid grid-cols-1 gap-3 md:grid-cols-2">
            {projects.map((p) => (
              <li key={p.project_id} className="rounded-xl border border-line p-4">
                <p className="text-sm font-semibold">{p.title}</p>
                <p className="mt-1 text-sm text-fg-muted">{p.description}</p>
                {p.skills && p.skills.length > 0 && (
                  <div className="mt-2 flex flex-wrap gap-1.5">
                    {p.skills.map((s) => (
                      <Badge key={s}>{s}</Badge>
                    ))}
                  </div>
                )}
              </li>
            ))}
          </ul>
        )}
      </Card>

      <StepFooter
        text={flagged > 0 ? `${flagged} skills still need your review. You can carry on and come back later.` : 'Your skills are ready. Next, see what you still need for your career goal.'}
        actionLabel="See your skill gaps"
        target="gaps"
        onNavigate={onNavigate}
      />

      <Card className="border-danger/30">
        <SectionTitle
          title="Your account"
          description={
            isGuest
              ? 'You’re using SkillForge as a guest. Sign up to keep your progress and come back from any device.'
              : account
                ? `Logged in as ${account.name} (${account.email}).`
                : undefined
          }
          action={isGuest ? <Button size="sm" onClick={() => onNavigate('signup')}>Sign up to save your progress</Button> : undefined}
        />
        <div className="flex flex-col divide-y divide-line">
          <div className="flex flex-wrap items-center justify-between gap-3 pb-5">
            <div className="max-w-lg">
              <p className="text-sm font-semibold">Delete my data</p>
              <p className="text-[13px] text-fg-muted">
                Removes your resume, skills and all results, and keeps your account so you can start again. This can’t be undone.
              </p>
            </div>
            {confirmDelete ? (
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-sm font-medium">Delete your data?</span>
                <Button variant="danger" onClick={() => resetAll()}>Yes, delete my data</Button>
                <Button variant="ghost" onClick={() => setConfirmDelete(false)}>Cancel</Button>
              </div>
            ) : (
              <Button variant="danger" onClick={() => setConfirmDelete(true)}>Delete my data</Button>
            )}
          </div>
          <div className="flex flex-wrap items-center justify-between gap-3 pt-5">
            <div className="max-w-lg">
              <p className="text-sm font-semibold">Delete my account</p>
              <p className="text-[13px] text-fg-muted">
                {isGuest
                  ? 'Deletes this guest account and everything in it. This can’t be undone.'
                  : 'Deletes your account and everything in it, and logs you out. This can’t be undone.'}
              </p>
            </div>
            {confirmAccountDelete ? (
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-sm font-medium">Delete your account for good?</span>
                <Button variant="danger" disabled={deletingAccount} onClick={handleDeleteAccount}>
                  {deletingAccount ? 'Deleting…' : 'Yes, delete my account'}
                </Button>
                <Button variant="ghost" disabled={deletingAccount} onClick={() => setConfirmAccountDelete(false)}>Cancel</Button>
              </div>
            ) : (
              <Button variant="danger" onClick={() => setConfirmAccountDelete(true)}>Delete my account</Button>
            )}
          </div>
        </div>
        {accountDeleteError && <ErrorAlert className="mt-4" message={accountDeleteError} />}
      </Card>
    </div>
  );
};

export default ProfilePage;
