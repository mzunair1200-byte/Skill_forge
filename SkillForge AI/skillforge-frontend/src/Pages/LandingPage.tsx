import React, { useState } from 'react';
import { ArrowRight, ArrowUpRight, Check, Plus } from 'lucide-react';
import { MotionConfig } from 'motion/react';
import { PageId } from '../Components/Layout/AppShell';
import Photo from '../Components/UI/Photo';
import DisclaimerBanner from '../Components/Layout/DisclaimerBanner';
import { CareersPreview, GapsPreview, HeroPreview, PlanPreview, ResumePreview } from '../Components/Landing/Previews';
import { buttonClass } from '../utils/ui';
import { PHOTOS } from '../utils/photos';
import { useProfile } from '../context/ProfileContext';
import { HeroFloat, HeroHeadline, HeroPart, HeroText, Reveal, StaggerItem, StaggerList, ZoomOutBackground } from '../Components/Landing/Motion';

// Hero illustration made in Canva (public/hero-illustration.webp, 1600x1205). Until that file exists, or if it fails to
// load, the hero shows HeroPreview (an HTML preview of results) instead.
const HERO_IMAGE = '/hero-illustration.webp';

const HeroImage: React.FC = () => {
  const [failed, setFailed] = useState(false);
  if (failed) return <HeroPreview />;
  return (
    <div className="overflow-hidden rounded-3xl border border-line bg-white">
      <img
        src={HERO_IMAGE}
        alt="A student with a laptop climbing steps towards a briefcase and a flag, passing a resume score, skills and a progress bar"
        width={1600}
        height={1205}
        loading="eager"
        decoding="async"
        onError={() => setFailed(true)}
        className="h-auto w-full"
      />
    </div>
  );
};

interface LandingPageProps {
  onNavigate: (page: PageId) => void;
}

// "Why you need SkillForge": the problem students face, and what SkillForge does about it.
const REASONS = [
  {
    problem: 'Resumes are often screened by software before a person reads them.',
    answer: 'We score your resume on the things those systems look for and tell you what to fix first.',
  },
  {
    problem: 'Job posts list a long string of skills, and it’s hard to tell which ones you already have.',
    answer: 'We compare your skills with a career and sort them into have, partly there and missing.',
  },
  {
    problem: 'There are thousands of courses and no clear order to take them in.',
    answer: 'Your learning plan puts the basics first and picks free resources for each skill.',
  },
  {
    problem: 'Many students finish their degree without knowing which career suits them.',
    answer: 'We match you to careers using your skills, background and interests, and explain why.',
  },
];

const STEPS = [
  { title: 'Upload your resume', text: 'A PDF or Word file. We read it, score it and list your skills in under a minute.' },
  { title: 'Check what we found', text: 'Keep, fix or remove the skills we picked out, and add any we missed.' },
  { title: 'See your gaps', text: 'Pick a career and see which skills you have, which you partly have and which you need.' },
  { title: 'Follow your plan', text: 'Learn the missing skills in the right order, then show them off in your portfolio.' },
];

// "How it works": one row per tool, with a small preview.
const FEATURES: Array<{ page: PageId; title: string; text: string; points: string[]; preview: React.ReactNode }> = [
  {
    page: 'resume',
    title: 'A resume check you can act on',
    text: 'Get a score out of 100 based on five things hiring systems look at, with the changes that will help most listed first.',
    points: ['Sections, contact details and layout', 'How easy it is to read', 'Skills and experience, with clear tips'],
    preview: <ResumePreview />,
  },
  {
    page: 'gaps',
    title: 'Know exactly what’s missing',
    text: 'Choose a career and we compare it with your skills. Close matches count as “partly there”, so you get credit for what you already know.',
    points: ['Have, partly there and missing at a glance', 'The most important gaps first', 'Switch careers to compare'],
    preview: <GapsPreview />,
  },
  {
    page: 'learning',
    title: 'A learning plan in the right order',
    text: 'We add the basics you need first, put the skills in order and suggest free courses and guides checked for each one.',
    points: ['Foundations before advanced skills', 'Free resources for every step', 'An estimate of how long it takes'],
    preview: <PlanPreview />,
  },
  {
    page: 'recommendations',
    title: 'Careers that fit you, and why',
    text: 'See which careers suit your skills and interests, what employers are asking for, and how to present your work in a portfolio.',
    points: ['A clear reason for every match', 'Job market trends by role and skill', 'Portfolio tips for your field'],
    preview: <CareersPreview />,
  },
];

const FAQS = [
  {
    q: 'Is SkillForge free?',
    a: 'Yes. SkillForge is a university project and every part of it is free to use.',
  },
  {
    q: 'Do I need to create an account?',
    a: 'No. Click “Get started” and you can use everything straight away. If you want to keep your progress and come back later, or from another device, create a free account at any time. Everything you’ve done so far is kept.',
  },
  {
    q: 'What happens to my resume file?',
    a: 'We read the file to find your skills, education and experience, then delete it. Only the results are kept, and you can delete them, or your whole account, from the Skills page at any time.',
  },
  {
    q: 'Which files can I upload?',
    a: 'PDF or Word (.docx) files up to 5 MB. Scanned images of a resume can’t be read, so use the original file if you can.',
  },
  {
    q: 'I don’t have a resume yet. Can I still use it?',
    a: 'Yes. Add your skills by hand on the Skills page, and the skill gaps, careers and learning plan work the same way.',
  },
  {
    q: 'How is my resume score worked out?',
    a: 'We check five things: whether the usual sections are there, your contact details, the layout, how easy it is to read, and how clearly your skills and experience come across. Each counts for part of the score out of 100.',
  },
  {
    q: 'Can I trust the results?',
    a: 'Treat them as guidance. They’re based on your profile and the job data we have, and different employers look for different things. They can’t guarantee a job or an interview.',
  },
];

export const LandingPage: React.FC<LandingPageProps> = ({ onNavigate }) => {
  const { account, isGuest } = useProfile();
  const member = !!account && !isGuest;
  const startLabel = account ? 'Continue my journey' : 'Get started';

  const scrollToHow = () => document.getElementById('how-heading')?.scrollIntoView({ behavior: 'smooth', block: 'start' });

  return (
    // Phase M2: Motion (Framer Motion) animations; reducedMotion="user" turns movement off for people who ask for it.
    <MotionConfig reducedMotion="user">
      <div className="flex flex-col gap-24 sm:gap-32">
        {/* Hero */}
        <section className="grid grid-cols-1 items-center gap-12 pt-4 lg:grid-cols-[1.1fr_1fr] lg:gap-16 lg:pt-10">
          <HeroText>
            <HeroHeadline
              text="Find your way into the career you want."
              className="text-[2.6rem] font-normal leading-[1.05] tracking-tight sm:text-6xl lg:text-[4.25rem]"
            />
            <HeroPart>
              <p className="mt-6 max-w-lg text-base leading-relaxed text-fg-muted sm:text-lg">
                Check your resume, see the skills you have and the ones you’re missing, and get a clear plan to close the gap.
              </p>
            </HeroPart>
            <HeroPart className="mt-8 flex flex-wrap gap-3">
              <button type="button" onClick={() => onNavigate('dashboard')} className={buttonClass('primary', 'lg', 'group')}>
                {startLabel}
                <ArrowRight size={18} aria-hidden="true" className="transition-transform duration-200 motion-safe:group-hover:translate-x-1" />
              </button>
              <button type="button" onClick={scrollToHow} className={buttonClass('secondary', 'lg')}>
                See how it works
              </button>
            </HeroPart>
            <HeroPart>
              <ul className="mt-8 flex flex-wrap gap-x-6 gap-y-2 text-[13px] text-fg-muted">
                {['No sign-up needed', 'Your resume file is deleted after reading', 'Free to use'].map((t) => (
                  <li key={t} className="flex items-center gap-1.5">
                    <Check size={15} className="text-accent-text" aria-hidden="true" />
                    {t}
                  </li>
                ))}
              </ul>
            </HeroPart>
          </HeroText>
          <HeroFloat>
            <HeroImage />
          </HeroFloat>
        </section>

        {/* Why you need SkillForge */}
        <section aria-labelledby="why-heading" className="grid grid-cols-1 gap-10 lg:grid-cols-[1fr_2fr]">
          <Reveal>
            <h2 id="why-heading" className="text-3xl font-medium tracking-tight sm:text-4xl">Why you need SkillForge</h2>
            <p className="mt-3 max-w-xs text-[15px] text-fg-muted">Finding your first job is hard enough without guessing what employers want.</p>
          </Reveal>
          <StaggerList className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            {REASONS.map((r) => (
              <StaggerItem key={r.problem} lift className="flex flex-col gap-4 rounded-2xl border border-line bg-page p-6 transition-shadow hover:shadow-lg">
                <p className="text-lg leading-snug tracking-tight">{r.problem}</p>
                <p className="mt-auto flex gap-2 text-sm text-fg-muted">
                  <ArrowRight size={16} className="mt-0.5 shrink-0 text-accent-text" aria-hidden="true" />
                  {r.answer}
                </p>
              </StaggerItem>
            ))}
          </StaggerList>
        </section>

        {/* Steps */}
        <section aria-labelledby="steps-heading">
          <Reveal className="mb-10 flex flex-wrap items-end justify-between gap-4">
            <h2 id="steps-heading" className="text-3xl font-medium tracking-tight sm:text-4xl">Four steps to a clear plan</h2>
            <button type="button" onClick={() => onNavigate('dashboard')} className="inline-flex items-center gap-1 text-sm font-medium underline-offset-4 hover:underline">
              Start with step one <ArrowUpRight size={15} aria-hidden="true" />
            </button>
          </Reveal>
          <StaggerList as="ol" className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {STEPS.map((s, i) => (
              <StaggerItem key={s.title} lift className="flex flex-col gap-6 rounded-2xl bg-soft p-6">
                <span className="text-sm tabular-nums text-accent-text">0{i + 1}</span>
                <div>
                  <h3 className="text-lg font-medium tracking-tight">{s.title}</h3>
                  <p className="mt-2 text-sm leading-relaxed text-fg-muted">{s.text}</p>
                </div>
              </StaggerItem>
            ))}
          </StaggerList>
        </section>

        {/* How it works */}
        <section aria-labelledby="how-heading" className="scroll-mt-24">
          <Reveal>
            <h2 id="how-heading" className="mb-4 text-3xl font-medium tracking-tight sm:text-4xl">How it works</h2>
            <p className="mb-14 max-w-xl text-[15px] text-fg-muted">Each tool uses what the one before it found, so your results build on each other.</p>
          </Reveal>
          <div className="flex flex-col gap-20">
            {FEATURES.map((f, i) => (
              <article key={f.title} className="grid grid-cols-1 items-center gap-10 lg:grid-cols-2 lg:gap-16">
                <Reveal x={i % 2 === 1 ? 48 : -48} className={i % 2 === 1 ? 'lg:order-2' : undefined}>
                  <h3 className="text-2xl font-medium tracking-tight sm:text-3xl">{f.title}</h3>
                  <p className="mt-3 text-[15px] leading-relaxed text-fg-muted">{f.text}</p>
                  <ul className="mt-6 flex flex-col gap-2.5 text-sm">
                    {f.points.map((p) => (
                      <li key={p} className="flex items-start gap-2.5">
                        <Check size={16} className="mt-0.5 shrink-0 text-accent-text" aria-hidden="true" />
                        {p}
                      </li>
                    ))}
                  </ul>
                  <button
                    type="button"
                    onClick={() => onNavigate(f.page)}
                    className="mt-7 inline-flex items-center gap-1 text-sm font-medium underline-offset-4 hover:underline"
                  >
                    Try it <ArrowUpRight size={15} aria-hidden="true" />
                  </button>
                </Reveal>
                <Reveal x={i % 2 === 1 ? -48 : 48} delay={0.12} className="rounded-3xl bg-soft p-6 sm:p-10">
                  {f.preview}
                </Reveal>
              </article>
            ))}
          </div>
        </section>

        {/* FAQ */}
        <section aria-labelledby="faq-heading" className="grid grid-cols-1 gap-10 lg:grid-cols-[1fr_2fr]">
          <Reveal>
            <h2 id="faq-heading" className="text-3xl font-medium tracking-tight sm:text-4xl">Questions</h2>
            <p className="mt-3 max-w-xs text-[15px] text-fg-muted">Short answers to what students ask us most.</p>
          </Reveal>
          <StaggerList className="border-t border-line">
            {FAQS.map((f) => (
              <StaggerItem key={f.q}>
                <details className="group border-b border-line">
                  <summary className="flex cursor-pointer list-none items-center justify-between gap-4 py-5 text-left text-[17px] font-medium tracking-tight [&::-webkit-details-marker]:hidden">
                    {f.q}
                    <Plus size={18} className="shrink-0 text-fg-subtle transition-transform group-open:rotate-45" aria-hidden="true" />
                  </summary>
                  <p className="-mt-1 max-w-2xl pb-6 text-[15px] leading-relaxed text-fg-muted motion-safe:group-open:animate-[sf-rise_320ms_var(--sf-ease-out)_both]">{f.a}</p>
                </details>
              </StaggerItem>
            ))}
          </StaggerList>
        </section>

        {/* Closing call to action */}
        <section className="relative isolate overflow-hidden rounded-3xl bg-zinc-900">
          <ZoomOutBackground className="absolute inset-0 -z-10">
            <Photo photo={PHOTOS.ridges} width={1800} decorative />
          </ZoomOutBackground>
          <div className="absolute inset-0 -z-10 bg-zinc-950/55" aria-hidden="true" />
          <Reveal className="flex flex-col items-start gap-6 px-6 py-16 sm:px-12 sm:py-24">
            <h2 className="max-w-xl text-3xl font-normal leading-tight tracking-tight text-white sm:text-5xl">See the whole picture before you choose.</h2>
            <p className="max-w-md text-base text-zinc-200">It takes about a minute to get your first results. No sign-up needed.</p>
            <div className="flex flex-wrap gap-3">
              <button type="button" onClick={() => onNavigate('dashboard')} className={buttonClass('primary', 'lg')}>
                {startLabel}
                <ArrowRight size={18} aria-hidden="true" />
              </button>
              {!member && (
                <button type="button" onClick={() => onNavigate('login')} className={buttonClass('onPhoto', 'lg')}>
                  Log in
                </button>
              )}
            </div>
          </Reveal>
        </section>

        <DisclaimerBanner />
      </div>
    </MotionConfig>
  );
};

export default LandingPage;
