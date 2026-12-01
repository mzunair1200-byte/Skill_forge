import React from 'react';
import { ArrowRight, ArrowUpRight } from 'lucide-react';
import { PageId } from '../Components/Layout/AppShell';
import Photo, { LogoMark } from '../Components/UI/Photo';
import DisclaimerBanner from '../Components/Layout/DisclaimerBanner';
import { buttonClass } from '../utils/ui';
import { PHOTOS } from '../utils/photos';
import { useProfile } from '../context/ProfileContext';

interface LandingPageProps {
  onNavigate: (page: PageId) => void;
}

const STEPS = [
  { title: 'Upload your resume', text: 'We read it, give it a score out of 100 and list your skills. Fix anything we got wrong.' },
  { title: 'Choose a career', text: 'Compare careers that suit your skills and interests, with a clear reason for each match.' },
  { title: 'Close the gap', text: 'Learn the missing skills in the right order, then shape a portfolio that shows them off.' },
];

const FEATURES: Array<{ id: PageId; title: string; text: string }> = [
  { id: 'resume', title: 'Resume check', text: 'A score out of 100 and what to fix first.' },
  { id: 'recommendations', title: 'Career matches', text: 'Careers that fit you, and why.' },
  { id: 'gaps', title: 'Skill gaps', text: 'What you have, what you partly have, what you need.' },
  { id: 'learning', title: 'Learning plan', text: 'Basics first, with courses picked for each skill.' },
  { id: 'portfolio', title: 'Portfolio tips', text: 'What to show and how to present it.' },
  { id: 'market', title: 'Job market', text: 'Which roles and skills employers are hiring for.' },
];

export const LandingPage: React.FC<LandingPageProps> = ({ onNavigate }) => {
  const { account, isGuest } = useProfile();
  const member = !!account && !isGuest;
  // "Get started" opens the app straight away; a guest account is created there if needed (no sign-up first).
  const start: PageId = 'dashboard';

  return (
  <div className="flex flex-col gap-20 sm:gap-28">
    {/* Hero */}
    <section className="relative isolate overflow-hidden rounded-3xl bg-zinc-900">
      <Photo photo={PHOTOS.forestFog} width={1800} eager decorative className="absolute inset-0 -z-10" />
      <div className="absolute inset-0 -z-10 bg-gradient-to-t from-zinc-950/85 via-zinc-950/40 to-zinc-950/10" aria-hidden="true" />
      <div className="flex min-h-[540px] flex-col justify-end px-6 pb-10 pt-24 sm:min-h-[620px] sm:px-12 sm:pb-14">
        <h1 className="max-w-3xl text-[2.6rem] font-normal leading-[1.05] tracking-tight text-white sm:text-7xl">
          Find your way into the career you want.
        </h1>
        <div className="mt-8 flex flex-wrap items-end justify-between gap-6">
          <p className="max-w-md text-base leading-relaxed text-zinc-200 sm:text-lg">
            See the skills you have, the ones you’re missing, and a clear plan to close the gap.
          </p>
          <div className="flex flex-wrap gap-3">
            <button type="button" onClick={() => onNavigate(start)} className={buttonClass('inverse', 'lg', '!bg-white !text-zinc-900')}>
              {account ? 'Continue my journey' : 'Get started'}
              <ArrowRight size={18} aria-hidden="true" />
            </button>
            <button type="button" onClick={() => onNavigate(member ? 'resume' : 'login')} className={buttonClass('onPhoto', 'lg')}>
              {member ? 'Check my resume' : 'Log in'}
            </button>
          </div>
        </div>
      </div>
    </section>

    {/* Photo and text tiles */}
    <section aria-label="Why SkillForge" className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
      <div className="h-64 overflow-hidden rounded-2xl lg:h-auto">
        <Photo photo={PHOTOS.studying} width={800} />
      </div>
      <div className="flex flex-col justify-between gap-10 rounded-2xl bg-zinc-900 p-7 text-white">
        <span className="text-4xl leading-none text-zinc-500" aria-hidden="true">“</span>
        <p className="text-lg leading-snug">
          Many students finish their degree without a clear picture of which skills employers actually want.
        </p>
      </div>
      <button
        type="button"
        onClick={() => onNavigate('recommendations')}
        className="group relative isolate h-64 overflow-hidden rounded-2xl text-left lg:h-auto lg:min-h-72"
      >
        <Photo photo={PHOTOS.crossroads} width={800} decorative className="absolute inset-0 -z-10 transition-transform duration-500 group-hover:scale-105" />
        <div className="absolute inset-0 -z-10 bg-gradient-to-t from-zinc-950/80 to-transparent" aria-hidden="true" />
        <div className="flex h-full flex-col justify-end p-6 text-white">
          <p className="text-lg font-medium">Not sure which path to take?</p>
          <p className="mt-1 inline-flex items-center gap-1 text-sm text-zinc-200">
            Compare careers <ArrowUpRight size={15} aria-hidden="true" />
          </p>
        </div>
      </button>
      <div className="flex flex-col justify-between gap-10 rounded-2xl border border-line p-7">
        <div>
          <p className="text-2xl font-medium tracking-tight">Free, and no sign-up needed</p>
          <p className="mt-2 text-sm text-fg-muted">Start with your resume. Create an account later if you want to keep your progress.</p>
        </div>
        <div className="flex items-end justify-between">
          <button type="button" onClick={() => onNavigate('resume')} className="inline-flex items-center gap-1 text-sm font-medium underline-offset-4 hover:underline">
            Upload resume <ArrowUpRight size={15} aria-hidden="true" />
          </button>
          <LogoMark className="h-9 w-9 text-fg" />
        </div>
      </div>
    </section>

    {/* How it works */}
    <section aria-labelledby="how-heading" className="grid grid-cols-1 gap-10 lg:grid-cols-[1fr_2fr]">
      <h2 id="how-heading" className="text-3xl font-medium tracking-tight sm:text-4xl">How it works</h2>
      <ol className="border-t border-line">
        {STEPS.map((step, i) => (
          <li key={step.title} className="grid grid-cols-[3rem_1fr] gap-4 border-b border-line py-7 sm:grid-cols-[5rem_1fr_1.4fr]">
            <span className="text-sm tabular-nums text-fg-subtle">0{i + 1}</span>
            <h3 className="text-xl font-medium tracking-tight">{step.title}</h3>
            <p className="col-start-2 text-[15px] leading-relaxed text-fg-muted sm:col-start-auto">{step.text}</p>
          </li>
        ))}
      </ol>
    </section>

    {/* Everything in one place */}
    <section aria-labelledby="features-heading" className="grid grid-cols-1 gap-10 lg:grid-cols-[1fr_2fr]">
      <div>
        <h2 id="features-heading" className="text-3xl font-medium tracking-tight sm:text-4xl">Everything in one place</h2>
        <p className="mt-3 max-w-xs text-[15px] text-fg-muted">Six tools that work together, so each result builds on the last.</p>
      </div>
      <ul className="grid grid-cols-1 border-t border-line sm:grid-cols-2">
        {FEATURES.map((f) => (
          <li key={f.id} className="border-b border-line sm:odd:border-r sm:odd:pr-6 sm:even:pl-6">
            <button type="button" onClick={() => onNavigate(f.id)} className="group flex w-full items-start justify-between gap-4 py-6 text-left">
              <span>
                <span className="block text-lg font-medium tracking-tight">{f.title}</span>
                <span className="mt-1 block text-sm text-fg-muted">{f.text}</span>
              </span>
              <ArrowUpRight size={18} className="mt-1 shrink-0 text-fg-subtle transition-colors group-hover:text-fg" aria-hidden="true" />
            </button>
          </li>
        ))}
      </ul>
    </section>

    {/* Closing call to action */}
    <section className="relative isolate overflow-hidden rounded-3xl bg-zinc-900">
      <Photo photo={PHOTOS.ridges} width={1800} decorative className="absolute inset-0 -z-10" />
      <div className="absolute inset-0 -z-10 bg-zinc-950/55" aria-hidden="true" />
      <div className="flex flex-col items-start gap-6 px-6 py-16 sm:px-12 sm:py-24">
        <h2 className="max-w-xl text-3xl font-normal leading-tight tracking-tight text-white sm:text-5xl">See the whole picture before you choose.</h2>
        <button type="button" onClick={() => onNavigate(start)} className={buttonClass('inverse', 'lg', '!bg-white !text-zinc-900')}>
          {account ? 'Continue my journey' : 'Get started'}
          <ArrowRight size={18} aria-hidden="true" />
        </button>
      </div>
    </section>

    <DisclaimerBanner />
  </div>
  );
};

export default LandingPage;
