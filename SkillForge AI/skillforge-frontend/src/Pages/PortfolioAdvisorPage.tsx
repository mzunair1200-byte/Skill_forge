import React, { useEffect, useState } from 'react';
import { Check, Copy } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';
import VisualMockupPreview from '../Components/Portfolio/VisualMockupPreview';
import DisclaimerBanner from '../Components/Layout/DisclaimerBanner';
import ExampleDataNote from '../Components/Common/ExampleDataNote';
import LoadingSpinner from '../Components/Common/LoadingSpinner';
import ErrorAlert from '../Components/Common/ErrorAlert';
import NeedsResume from '../Components/Common/NeedsResume';
import { Badge, Button, Card, PageHeader, SectionTitle } from '../Components/UI/primitives';
import type { BadgeTone } from '../Components/UI/primitives';
import { inputClass } from '../utils/ui';
import { stepLabel } from '../utils/journey';
import { PageId } from '../Components/Layout/AppShell';
import StepFooter from '../Components/Journey/StepFooter';

const IMPORTANCE: Record<string, { label: string; tone: BadgeTone }> = {
  'must-have': { label: 'Must have', tone: 'solid' },
  recommended: { label: 'Recommended', tone: 'outline' },
  optional: { label: 'Optional', tone: 'neutral' },
};

const PROJECT_PRIORITY: Record<string, string> = {
  primary: 'Feature first',
  secondary: 'Also show',
  supporting: 'Supporting',
};

interface PortfolioAdvisorPageProps {
  onNavigate: (page: PageId) => void;
}

export const PortfolioAdvisorPage: React.FC<PortfolioAdvisorPageProps> = ({ onNavigate }) => {
  const { profile, hasSkillData, selectedRole, portfolioGuidance, loadPortfolioGuidance, loading, error } = useProfile();
  const needsResume = !!profile && !hasSkillData;
  const [goal, setGoal] = useState(profile?.career_goal || selectedRole?.title || '');
  const [copied, setCopied] = useState(false);

  // Runs once the profile is available (also when the page is opened directly by URL).
  useEffect(() => {
    if (!profile || !hasSkillData || portfolioGuidance) return;
    const initial = profile.career_goal || selectedRole?.title || '';
    // eslint-disable-next-line react/set-state-in-effect -- one-time sync when the profile arrives
    setGoal(initial);
    loadPortfolioGuidance(initial);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [profile?.profile_id, hasSkillData]);

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (goal.trim()) loadPortfolioGuidance(goal.trim());
  };

  const g = portfolioGuidance;

  const copyText = async () => {
    if (!g) return;
    const text = `${g.content_suggestions.hero_statement}\n\n${g.content_suggestions.elevator_pitch}`;
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // Clipboard can be blocked by the browser; nothing else to do.
    }
  };

  return (
    <div className="flex flex-col gap-8">
      <PageHeader
        eyebrow={stepLabel('portfolio')}
        title="Portfolio tips"
        description="Suggestions for what to include in your portfolio, how to present your projects, and a look that suits your field."
      />

      <ExampleDataNote module="portfolio" />

      {needsResume && <NeedsResume what="your portfolio tips" onNavigate={onNavigate} />}

      {!needsResume && (
      <Card>
        <form onSubmit={submit} className="flex flex-col gap-2 sm:flex-row sm:items-end">
          <div className="flex flex-1 flex-col gap-1.5">
            <label htmlFor="portfolio-goal" className="text-sm font-medium">Career you’re aiming for</label>
            <input
              id="portfolio-goal"
              value={goal}
              onChange={(e) => setGoal(e.target.value)}
              placeholder="e.g. Full-Stack AI Engineer"
              className={inputClass}
            />
          </div>
          <Button type="submit" disabled={!goal.trim()}>
            Get suggestions
          </Button>
        </form>
      </Card>
      )}

      {!needsResume && error && <ErrorAlert message={error} onRetry={() => loadPortfolioGuidance(goal)} />}

      {needsResume ? null : loading && !g ? (
        <LoadingSpinner message="Putting together your portfolio tips…" />
      ) : (
        g && (
          <>
            <Card>
              <SectionTitle
                title="Your introduction"
                description="Use this at the top of your portfolio. Edit it so it sounds like you."
                action={
                  <Button variant="secondary" size="sm" onClick={copyText}>
                    {copied ? <Check size={14} aria-hidden="true" /> : <Copy size={14} aria-hidden="true" />}
                    {copied ? 'Copied' : 'Copy text'}
                  </Button>
                }
              />
              <p className="text-xl font-semibold leading-snug tracking-tight">{g.content_suggestions.hero_statement}</p>
              <p className="mt-3 text-[15px] leading-relaxed text-fg-muted">{g.content_suggestions.elevator_pitch}</p>
              <div className="mt-4 flex flex-wrap gap-1.5">
                {g.content_suggestions.skills_highlighted.map((s) => (
                  <Badge key={s}>{s}</Badge>
                ))}
              </div>
            </Card>

            <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
              <Card>
                <SectionTitle title="Sections to include" />
                <ul className="flex flex-col gap-3">
                  {g.sections.map((s) => (
                    <li key={s.name} className="flex items-start gap-3">
                      <div className="min-w-0 flex-1">
                        <p className="text-sm font-semibold">{s.name}</p>
                        <p className="text-[13px] text-fg-muted">{s.description}</p>
                      </div>
                      <Badge tone={IMPORTANCE[s.importance]?.tone ?? 'neutral'}>{IMPORTANCE[s.importance]?.label ?? s.importance}</Badge>
                    </li>
                  ))}
                </ul>
              </Card>

              <Card>
                <SectionTitle title="Look and feel" description={g.design_suggestions.color_palette.rationale} />
                <ul className="flex flex-wrap gap-3" aria-label="Suggested colours">
                  {(['primary', 'secondary', 'accent', 'background'] as const).map((k) => (
                    <li key={k} className="flex flex-col items-center gap-1.5">
                      <span className="h-12 w-12 rounded-xl border border-line" style={{ background: g.design_suggestions.color_palette[k] }} />
                      <span className="text-xs font-medium capitalize">{k}</span>
                      <span className="text-xs text-fg-muted">{g.design_suggestions.color_palette[k]}</span>
                    </li>
                  ))}
                </ul>
                <dl className="mt-5 grid grid-cols-1 gap-3 text-sm">
                  <div>
                    <dt className="font-semibold">Fonts</dt>
                    <dd className="text-fg-muted">
                      {g.design_suggestions.typography.heading_font} for headings, {g.design_suggestions.typography.body_font} for text.{' '}
                      {g.design_suggestions.typography.style_tone}
                    </dd>
                  </div>
                  <div>
                    <dt className="font-semibold">Layout</dt>
                    <dd className="text-fg-muted">{g.design_suggestions.layout_structure}</dd>
                  </div>
                </dl>
              </Card>
            </div>

            <Card>
              <SectionTitle title="Projects to feature" description="Lead with the projects that best show the skills employers want." />
              <ul className="grid grid-cols-1 gap-4 md:grid-cols-2">
                {g.content_suggestions.projects.map((p) => (
                  <li key={p.project_title} className="rounded-xl border border-line p-4">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <p className="text-sm font-semibold">{p.project_title}</p>
                      <Badge tone={p.priority === 'primary' ? 'solid' : 'outline'}>{PROJECT_PRIORITY[p.priority] ?? p.priority}</Badge>
                    </div>
                    <p className="mt-1 text-sm text-fg-muted">{p.tagline}</p>
                    <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-fg-muted">
                      {p.bullet_points.map((b, i) => (
                        <li key={i}>{b}</li>
                      ))}
                    </ul>
                    <p className="mt-3 text-[13px] text-fg-muted">
                      <span className="font-medium text-fg">Show as:</span> {p.recommended_format}
                    </p>
                    <div className="mt-2 flex flex-wrap gap-1.5">
                      {p.technologies_to_highlight.map((t) => (
                        <Badge key={t}>{t}</Badge>
                      ))}
                    </div>
                  </li>
                ))}
              </ul>
            </Card>

            <VisualMockupPreview guidance={g} />

            <StepFooter
              text="Last step: see which roles and skills employers are hiring for."
              actionLabel="Explore the job market"
              target="market"
              onNavigate={onNavigate}
            />
          </>
        )
      )}

      <DisclaimerBanner />
    </div>
  );
};

export default PortfolioAdvisorPage;
