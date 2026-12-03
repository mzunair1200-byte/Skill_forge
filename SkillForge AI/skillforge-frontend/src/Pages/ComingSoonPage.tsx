import React from 'react';
import { ArrowRight } from 'lucide-react';
import { PageId } from '../Components/Layout/AppShell';
import { Card, PageHeader } from '../Components/UI/primitives';
import { buttonClass } from '../utils/ui';
import { stepLabel } from '../utils/journey';

type NextPhasePage = 'portfolio' | 'market';

interface ComingSoonPageProps {
  page: NextPhasePage;
  onNavigate: (page: PageId) => void;
}

// What each next-phase module will do (team document: visible, functionality restricted). No example numbers.
const MODULES: Record<NextPhasePage, { title: string; intro: string; features: string[] }> = {
  portfolio: {
    title: 'Portfolio advisor',
    intro: 'This part will help you show your work to employers in the best way for the career you chose.',
    features: [
      'A short introduction and pitch written from your own skills and projects',
      'Which sections your portfolio needs, and which projects to put first',
      'How to describe each project so the skills employers look for stand out',
      'Colours, fonts and a layout idea that suit your field',
    ],
  },
  market: {
    title: 'Job market',
    intro: 'This part will show what employers are hiring for, so you can see where your chosen career is heading.',
    features: [
      'Which careers have the most job posts, and how that changes over time',
      'The skills asked for most often in each career',
      'Differences between cities and remote work',
      'A clear note on where the job data comes from and how much of it there is',
    ],
  },
};

/** Shown instead of the Portfolio and Job market pages until those modules are built (plan Phase E5). */
export const ComingSoonPage: React.FC<ComingSoonPageProps> = ({ page, onNavigate }) => {
  const m = MODULES[page];
  return (
    <div className="flex flex-col gap-8">
      <PageHeader eyebrow={stepLabel(page)} title={m.title} description={m.intro} />

      <Card className="flex flex-col gap-6">
        <div>
          <h2 className="text-lg font-medium tracking-tight">What it will do</h2>
          <ol className="mt-4 flex flex-col">
            {m.features.map((f, i) => (
              <li key={f} className="flex gap-4 border-t border-line py-3 text-[15px] first:border-t-0">
                <span className="w-6 shrink-0 text-[13px] tabular-nums text-fg-subtle">0{i + 1}</span>
                <span>{f}</span>
              </li>
            ))}
          </ol>
        </div>
        <p className="border-t border-line pt-5 text-sm text-fg-muted">
          We are building this in the next phase of the project. Until then, your learning plan is the best place to
          keep going.
        </p>
        <div className="flex flex-wrap gap-2">
          <button type="button" onClick={() => onNavigate('learning')} className={buttonClass('primary', 'md')}>
            Go to my learning plan
            <ArrowRight size={16} aria-hidden="true" />
          </button>
          <button type="button" onClick={() => onNavigate('dashboard')} className={buttonClass('ghost', 'md')}>
            Back to my journey
          </button>
        </div>
      </Card>
    </div>
  );
};

export default ComingSoonPage;
