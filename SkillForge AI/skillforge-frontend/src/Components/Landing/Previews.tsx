import React from 'react';
import { cx } from '../../utils/ui';

/*
 * Small, static previews of SkillForge's results for the landing page. They are built in HTML (not images) so
 * they follow the light/dark theme, and they are hidden from screen readers: each has a text label instead.
 * All values are examples.
 */

const Frame: React.FC<{ label: string; className?: string; children: React.ReactNode }> = ({ label, className = '', children }) => (
  <div role="img" aria-label={label} className={cx('rounded-2xl border border-line bg-surface p-5 shadow-sm', className)}>
    <div aria-hidden="true">{children}</div>
  </div>
);

const STATUS = {
  have: { dot: 'bg-success', text: 'You have it' },
  partly: { dot: 'bg-warning-fill', text: 'Partly there' },
  missing: { dot: 'bg-danger', text: 'Missing' },
} as const;

/**
 * Hero picture until the Canva illustration is ready: a resume score, a skill match and a learning plan.
 * To use the illustration instead, replace <HeroPreview /> in LandingPage with an <img>.
 */
export const HeroPreview: React.FC = () => (
  <div className="relative mx-auto w-full max-w-md lg:max-w-none">
    <Frame label="Example of SkillForge results: resume score 82 out of 100, 68% match for Data Scientist, a 9-week learning plan">
      <div className="flex items-center gap-5">
        <div className="flex h-24 w-24 shrink-0 items-center justify-center rounded-full" style={{ background: 'conic-gradient(var(--sf-accent) 82%, var(--sf-subtle) 0)' }}>
          <div className="flex h-[78px] w-[78px] flex-col items-center justify-center rounded-full bg-surface">
            <span className="text-2xl font-medium tracking-tight">82</span>
            <span className="text-[11px] text-fg-muted">out of 100</span>
          </div>
        </div>
        <div className="min-w-0">
          <p className="text-[13px] text-fg-muted">Resume score</p>
          <p className="text-lg font-medium tracking-tight">Good. A few quick fixes left.</p>
        </div>
      </div>

      <div className="mt-5 border-t border-line pt-5">
        <div className="flex items-baseline justify-between">
          <p className="text-[13px] text-fg-muted">Match for Data Scientist</p>
          <p className="text-lg font-medium">68%</p>
        </div>
        <div className="mt-2 flex h-2.5 gap-0.5 overflow-hidden rounded-full">
          <div className="bg-primary" style={{ flex: 8 }} />
          <div className="bg-warning-fill" style={{ flex: 3 }} />
          <div className="bg-line-strong" style={{ flex: 4 }} />
        </div>
        <ul className="mt-4 grid grid-cols-2 gap-2 text-[13px]">
          {([
            ['Python', 'have'],
            ['SQL', 'have'],
            ['Statistics', 'partly'],
            ['Machine learning', 'missing'],
          ] as const).map(([skill, status]) => (
            <li key={skill} className="flex items-center gap-2 rounded-lg bg-soft px-2.5 py-1.5">
              <span className={cx('h-2 w-2 shrink-0 rounded-full', STATUS[status].dot)} />
              <span className="truncate">{skill}</span>
            </li>
          ))}
        </ul>
      </div>
    </Frame>

    <div className="absolute -bottom-6 -left-4 hidden rounded-2xl border border-line bg-surface px-4 py-3 shadow-md sm:block" aria-hidden="true">
      <p className="text-[12px] text-fg-muted">Your learning plan</p>
      <p className="text-base font-medium">9 weeks · 6 skills</p>
    </div>
    <span className="absolute -right-2 -top-3 rounded-full bg-accent-strong px-3 py-1 text-[12px] font-medium text-accent-fg shadow-sm" aria-hidden="true">
      Example
    </span>
  </div>
);

/** Resume check: the five things we score. */
export const ResumePreview: React.FC = () => (
  <Frame label="Example resume check with five scores: sections, contact details, layout, readability, skills and experience">
    <p className="mb-4 text-sm font-medium">What we check</p>
    <ul className="flex flex-col gap-3 text-[13px]">
      {([
        ['Sections', 100],
        ['Contact details', 75],
        ['Layout', 90],
        ['Easy to read', 70],
        ['Skills and experience', 80],
      ] as const).map(([name, value]) => (
        <li key={name}>
          <div className="mb-1 flex justify-between">
            <span>{name}</span>
            <span className="text-fg-muted">{value}</span>
          </div>
          <div className="h-1.5 overflow-hidden rounded-full bg-subtle">
            <div className="h-full rounded-full bg-accent" style={{ width: `${value}%` }} />
          </div>
        </li>
      ))}
    </ul>
  </Frame>
);

/** Skill gaps: have / partly / missing. */
export const GapsPreview: React.FC = () => (
  <Frame label="Example skill gap list: skills you have, skills you partly have and skills you are missing">
    <p className="mb-4 text-sm font-medium">Frontend developer</p>
    <ul className="flex flex-col divide-y divide-line text-[13px]">
      {([
        ['React', 'have', ''],
        ['TypeScript', 'partly', 'You know JavaScript, which is close'],
        ['Testing', 'missing', 'High priority'],
        ['Accessibility', 'missing', 'Medium priority'],
      ] as const).map(([skill, status, note]) => (
        <li key={skill} className="flex items-center gap-3 py-2.5">
          <span className={cx('h-2 w-2 shrink-0 rounded-full', STATUS[status].dot)} />
          <span className="flex-1">
            <span className="block font-medium">{skill}</span>
            {note && <span className="block text-[12px] text-fg-muted">{note}</span>}
          </span>
          <span className="text-[12px] text-fg-muted">{STATUS[status].text}</span>
        </li>
      ))}
    </ul>
  </Frame>
);

/** Learning plan: basics first. */
export const PlanPreview: React.FC = () => (
  <Frame label="Example learning plan in three steps: computer networking, then cloud basics, then Kubernetes">
    <p className="mb-4 text-sm font-medium">Your learning plan</p>
    <ol className="flex flex-col gap-0 text-[13px]">
      {([
        ['Computer networking', 'Needed before cloud basics', '2 weeks'],
        ['Cloud basics', 'Missing for Cloud engineer', '3 weeks'],
        ['Kubernetes', 'Builds on cloud basics', '4 weeks'],
      ] as const).map(([skill, why, weeks], i, all) => (
        <li key={skill} className="relative flex gap-3 pb-4 last:pb-0">
          {i < all.length - 1 && <span className="absolute left-[11px] top-6 h-[calc(100%-18px)] w-px bg-line" />}
          <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-accent-soft text-[12px] font-medium text-accent-text">{i + 1}</span>
          <span className="flex-1">
            <span className="block font-medium">{skill}</span>
            <span className="block text-[12px] text-fg-muted">{why}</span>
          </span>
          <span className="text-[12px] text-fg-muted">{weeks}</span>
        </li>
      ))}
    </ol>
  </Frame>
);

/** Careers and job market: how well careers fit. */
export const CareersPreview: React.FC = () => (
  <Frame label="Example career matches: Full-stack developer 84%, Data scientist 71%, Cloud engineer 63%">
    <p className="mb-4 text-sm font-medium">Careers that fit you</p>
    <ul className="flex flex-col gap-3 text-[13px]">
      {([
        ['Full-stack developer', 84],
        ['Data scientist', 71],
        ['Cloud engineer', 63],
      ] as const).map(([role, fit], i) => (
        <li key={role}>
          <div className="mb-1 flex justify-between">
            <span className="font-medium">{role}</span>
            <span className="text-fg-muted">{fit}% fit</span>
          </div>
          <div className="h-1.5 overflow-hidden rounded-full bg-subtle">
            <div className={cx('h-full rounded-full', i === 0 ? 'bg-accent' : 'bg-fg-subtle')} style={{ width: `${fit}%` }} />
          </div>
        </li>
      ))}
    </ul>
  </Frame>
);

export default HeroPreview;
