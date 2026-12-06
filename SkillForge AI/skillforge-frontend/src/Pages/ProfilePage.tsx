import React, { useEffect, useState } from 'react';
import { Check, X } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';
import { PageId } from '../Components/Layout/AppShell';
import ErrorAlert from '../Components/Common/ErrorAlert';
import SkillReviewList from '../Components/Resume/SkillReviewList';
import StepFooter from '../Components/Journey/StepFooter';
import { Badge, Button, Card, PageHeader, SectionTitle, SelectField } from '../Components/UI/primitives';
import type { ExperienceLevel } from '../API_Client/types';
import { inputClass } from '../utils/ui';
import { stepLabel } from '../utils/journey';
import { dateRange, joinParts } from '../utils/labels';

interface ProfilePageProps {
  onNavigate: (page: PageId) => void;
}

// Phase E4/E5: used by the career recommendations (a hint in the explanation).
const EXPERIENCE_LEVELS: Array<[ExperienceLevel, string]> = [
  ['', 'Prefer not to say'],
  ['student', 'Student'],
  ['fresh_graduate', 'Fresh graduate'],
  ['1_3_years', '1 to 3 years of work'],
  ['3_plus_years', 'More than 3 years of work'],
];

const EXPERIENCE_TYPE: Record<string, string> = {
  job: 'Job',
  internship: 'Internship',
  freelance: 'Freelance',
  research: 'Research',
};

export const ProfilePage: React.FC<ProfilePageProps> = ({ onNavigate }) => {
  const { profile, roles, skills, education, experience, projects, updateProfileInfo, setSelectedRoleId, addSkill, confirmSkill, editSkill, discardSkill } =
    useProfile();
  // A goal typed before the list existed stays selectable until the user picks a career from the list.
  const savedGoal = profile?.career_goal.trim() ?? '';
  const ownGoal = savedGoal && !roles.some((r) => r.title.toLowerCase() === savedGoal.toLowerCase()) ? savedGoal : '';

  const [careerGoal, setCareerGoal] = useState(profile?.career_goal || '');
  const [background, setBackground] = useState(profile?.academic_background || '');
  const [interests, setInterests] = useState<string[]>(profile?.interests || []);
  const [interestInput, setInterestInput] = useState('');
  const [experienceLevel, setExperienceLevel] = useState<ExperienceLevel>(profile?.experience_level || '');
  const [industry, setIndustry] = useState(profile?.preferred_industry || '');
  const [saved, setSaved] = useState(false);
  const [saveError, setSaveError] = useState<string | null>(null);

  // Fill the form once the profile has loaded (e.g. when this page is opened directly by URL),
  // so saving never overwrites the stored profile with empty fields.
  useEffect(() => {
    if (!profile) return;
    // eslint-disable-next-line react/set-state-in-effect -- one-time sync when the profile arrives
    setCareerGoal(roles.find((r) => r.title.toLowerCase() === profile.career_goal.trim().toLowerCase())?.title ?? profile.career_goal.trim());
    setBackground(profile.academic_background || '');
    setInterests(profile.interests || []);
    setExperienceLevel(profile.experience_level || '');
    setIndustry(profile.preferred_industry || '');
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [profile?.profile_id, roles.length]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!profile) return;
    try {
      // The career goal is also the target career for Skill gaps and the Learning plan.
      const goalRole = roles.find((r) => r.title === careerGoal);
      await updateProfileInfo({
        career_goal: careerGoal.trim(),
        academic_background: background.trim(),
        interests,
        experience_level: experienceLevel,
        preferred_industry: industry.trim(),
      });
      if (goalRole) setSelectedRoleId(goalRole.role_id);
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
        description="What we learned from your resume, plus what you tell us. Everything here is optional, but the more we know, the better your career matches and learning plan will be."
      />

      <SkillReviewList skills={skills} onConfirm={confirmSkill} onEdit={editSkill} onDiscard={discardSkill} onAddSkill={addSkill} />

      <Card>
        <SectionTitle title="About you" description="Used to suggest careers that fit what you want." />
        <form onSubmit={handleSave} className="flex flex-col gap-5">
          <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
            <SelectField
              label="Career goal"
              id="career-goal"
              value={careerGoal}
              onChange={(e) => setCareerGoal(e.target.value)}
            >
              <option value="">Not sure yet</option>
              {roles.map((r) => (
                <option key={r.role_id} value={r.title}>{r.title}</option>
              ))}
              {ownGoal && <option value={ownGoal}>{ownGoal} (your own words)</option>}
            </SelectField>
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
            <SelectField
              label="Experience level"
              id="experience-level"
              value={experienceLevel}
              onChange={(e) => setExperienceLevel(e.target.value as ExperienceLevel)}
            >
              {EXPERIENCE_LEVELS.map(([value, label]) => (
                <option key={value} value={value}>{label}</option>
              ))}
            </SelectField>
            <div className="flex flex-col gap-1.5">
              <label htmlFor="industry" className="text-sm font-medium">Preferred industry</label>
              <input
                id="industry"
                value={industry}
                onChange={(e) => setIndustry(e.target.value)}
                placeholder="e.g. Healthcare, banking, games"
                maxLength={100}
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
                    {joinParts(x.organization, dateRange(x.start_date, x.end_date))}
                  </p>
                  {/* one bullet per line, as on the resume */}
                  <p className="mt-1 whitespace-pre-line text-sm text-fg-muted">{x.description}</p>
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
                  <p className="text-sm font-semibold">
                    {ed.degree && ed.field ? `${ed.degree} in ${ed.field}` : ed.degree || ed.field || ed.institution}
                  </p>
                  <p className="text-[13px] text-fg-muted">
                    {joinParts(ed.institution, dateRange(ed.start_year, ed.end_year))}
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
                <p className="mt-1 whitespace-pre-line text-sm text-fg-muted">{p.description}</p>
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
    </div>
  );
};

export default ProfilePage;
