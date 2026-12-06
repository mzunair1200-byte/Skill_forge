import React, { useEffect, useRef, useState } from 'react';
import { motion, useMotionValue, useReducedMotion, useScroll, useSpring, useTransform } from 'motion/react';
import { BarChart3, BookOpen, Briefcase, Compass, FileText, LayoutGrid, ListChecks, MapPin, Target } from 'lucide-react';
import { LogoMark } from '../UI/Photo';
import { cx } from '../../utils/ui';

/*
 * Landing hero picture (2026-12-06, idea from the user's Dribbble reference video): the real app on a laptop with
 * the job board on a phone in front of it. Both start tilted back in 3D and straighten as the visitor scrolls; the
 * scene also leans a little towards the mouse. The screens are built in HTML (not screenshots) so they follow the
 * light / dark theme and stay sharp; every value is an example. Reduced motion: no tilt, no movement.
 */

const SCREEN_W = 1000; // the laptop screen is laid out at this width, then scaled to fit
const SCREEN_H = 610;
const PHONE_W = 250;
const PHONE_H = 500;

/** Scale factor so a box designed `designWidth` px wide fills its container. */
function useFitScale(designWidth: number) {
  const ref = useRef<HTMLDivElement>(null);
  const [scale, setScale] = useState(1);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const update = () => setScale(el.clientWidth / designWidth);
    update();
    const ro = new ResizeObserver(update);
    ro.observe(el);
    return () => ro.disconnect();
  }, [designWidth]);
  return { ref, scale };
}

const NAV = [
  { icon: Compass, label: 'My journey', active: true },
  { icon: FileText, label: 'Resume' },
  { icon: ListChecks, label: 'Skills' },
  { icon: Target, label: 'Skill gaps' },
  { icon: Briefcase, label: 'Careers' },
  { icon: BookOpen, label: 'Learning plan' },
  { icon: LayoutGrid, label: 'Portfolio' },
  { icon: BarChart3, label: 'Job market' },
];

const JOURNEY = [
  { n: '01', t: 'Resume', s: 'Score 74 / 100', done: true },
  { n: '02', t: 'Skills', s: '11 confirmed', done: true },
  { n: '03', t: 'Skill gaps', s: '5 skills to learn', done: true },
  { n: '04', t: 'Career', s: 'Up next', next: true },
  { n: '05', t: 'Learning', s: 'Not started' },
];

const GAPS: Array<[string, 'Missing' | 'Partly there', string]> = [
  ['Machine Learning', 'Missing', 'High priority'],
  ['Statistics', 'Partly there', 'High priority'],
  ['Data Visualization', 'Missing', 'Medium priority'],
];

const CAREERS: Array<[string, number]> = [
  ['Data Analyst', 81],
  ['Data Scientist', 72],
  ['BI Analyst', 68],
];

/** The laptop screen: the My journey page as it looks in the app (example values). */
const LaptopScreen: React.FC = () => (
  <div className="flex h-full bg-page text-fg" style={{ width: SCREEN_W, height: SCREEN_H }}>
    <aside className="flex w-[180px] shrink-0 flex-col gap-1 border-r border-line bg-soft px-3 py-4">
      <div className="mb-4 flex items-center gap-2 px-2">
        <LogoMark className="h-5 w-5" />
        <span className="text-[14px] font-semibold tracking-tight">SkillForge</span>
      </div>
      {NAV.map(({ icon: Icon, label, active }) => (
        <div key={label} className={cx('flex items-center gap-2.5 rounded-lg px-2.5 py-[7px] text-[12px]', active ? 'bg-subtle font-medium text-fg' : 'text-fg-muted')}>
          <Icon size={14} className={active ? 'text-accent' : ''} />
          {label}
        </div>
      ))}
    </aside>
    <main className="min-w-0 flex-1 px-8 py-6">
      <p className="text-[12px] text-fg-muted">Your path to Data Analyst</p>
      <p className="mt-1 text-[28px] font-medium tracking-tight">You’re 3 of 5 steps in</p>
      <div className="mt-4 grid grid-cols-5 gap-3">
        {JOURNEY.map((j) => (
          <div key={j.n}>
            <div className={cx('h-[3px] rounded-full', j.done ? 'bg-accent' : j.next ? 'bg-fg-subtle' : 'bg-line')} />
            <p className="mt-2 text-[12px]"><span className="text-fg-subtle">{j.n}</span> <span className="font-medium">{j.t}</span></p>
            <p className="text-[11px] text-fg-muted">{j.s}</p>
          </div>
        ))}
      </div>
      <div className="mt-5 flex items-center justify-between rounded-xl border border-line border-l-[3px] border-l-accent bg-surface px-5 py-4">
        <div>
          <p className="text-[11px] text-fg-muted">Next step, 4 of 5</p>
          <p className="text-[17px] font-medium tracking-tight">Choose your career</p>
          <p className="text-[11px] text-fg-muted">Compare careers that fit your skills and interests.</p>
        </div>
        <span className="rounded-full bg-accent-strong px-4 py-2 text-[12px] font-medium text-accent-fg">Choose your career →</span>
      </div>
      <div className="mt-5 grid grid-cols-3 gap-6">
        {[
          ['Resume score', '74 / 100'],
          ['Role match', '64%'],
          ['Top career fit', '81%'],
        ].map(([k, v]) => (
          <div key={k} className="border-t border-line pt-2">
            <p className="text-[11px] text-fg-muted">{k}</p>
            <p className="text-[26px] font-medium tracking-tight">{v}</p>
          </div>
        ))}
      </div>
      <div className="mt-4 grid grid-cols-2 gap-4">
        <div className="rounded-xl border border-line bg-surface p-4">
          <p className="text-[13px] font-medium">Skills to work on next</p>
          {GAPS.map(([skill, status, prio]) => (
            <div key={skill} className="mt-2.5 flex items-center justify-between text-[11px]">
              <span>{skill}</span>
              <span className="flex items-center gap-3">
                <span className={cx('rounded-full px-2 py-0.5', status === 'Missing' ? 'bg-danger-soft text-danger' : 'bg-warning-soft text-warning')}>{status}</span>
                <span className="w-20 text-right text-fg-muted">{prio}</span>
              </span>
            </div>
          ))}
        </div>
        <div className="rounded-xl border border-line bg-surface p-4">
          <p className="text-[13px] font-medium">Best-fit careers</p>
          {CAREERS.map(([name, fit], i) => (
            <div key={name} className="mt-2.5 text-[11px]">
              <div className="flex justify-between"><span>{name}</span><span className="text-fg-muted">{fit}% fit</span></div>
              <div className="mt-1 h-1 rounded-full bg-subtle">
                <div className={cx('h-1 rounded-full', i === 0 ? 'bg-accent' : 'bg-fg-subtle')} style={{ width: `${fit}%` }} />
              </div>
            </div>
          ))}
        </div>
      </div>
    </main>
  </div>
);

/** The phone screen: one job-board card with "You have 5 of 7 skills" (example values, made-up company). */
const PhoneScreen: React.FC = () => (
  <div className="flex h-full flex-col bg-page px-3.5 pt-8 text-fg" style={{ width: PHONE_W, height: PHONE_H }}>
    <p className="text-[10px] text-fg-muted">Skill gaps</p>
    <p className="text-[17px] font-medium tracking-tight">Job posts for you</p>
    <div className="mt-3 rounded-xl border border-line bg-surface p-3">
      <div className="flex items-start gap-2.5">
        <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-accent-soft text-[11px] font-semibold text-accent-text">NT</span>
        <div className="min-w-0">
          <p className="text-[12px] font-medium leading-tight">Junior Data Analyst</p>
          <p className="mt-0.5 flex items-center gap-1 text-[10px] text-fg-muted"><MapPin size={9} /> Nimbus Tech · Lahore</p>
        </div>
      </div>
      <div className="mt-2.5 flex flex-wrap gap-1 text-[9px]">
        {['On-site', 'Full time', 'Up to 1 year'].map((t) => (
          <span key={t} className="rounded-md bg-subtle px-1.5 py-0.5 text-fg-muted">{t}</span>
        ))}
      </div>
      <p className="mt-3 text-[10px] text-fg-muted">You have <span className="font-medium text-fg">5 of 7</span> skills</p>
      <div className="mt-1 flex h-1.5 gap-0.5 overflow-hidden rounded-full">
        <div className="bg-accent" style={{ flex: 5 }} />
        <div className="bg-line-strong" style={{ flex: 2 }} />
      </div>
      <div className="mt-2.5 flex flex-wrap gap-1 text-[9px]">
        {['Excel', 'Power BI'].map((s) => <span key={s} className="rounded-full bg-danger-soft px-1.5 py-0.5 text-danger">{s}</span>)}
        {['SQL', 'Python', 'Statistics'].map((s) => <span key={s} className="rounded-full bg-success-soft px-1.5 py-0.5 text-success">{s}</span>)}
      </div>
      <div className="mt-3 rounded-full bg-accent-strong py-1.5 text-center text-[10px] font-medium text-accent-fg">Check my skills</div>
    </div>
    <div className="mt-2.5 rounded-xl border border-line bg-surface p-3 opacity-70">
      <p className="text-[12px] font-medium">BI Analyst Intern</p>
      <p className="text-[10px] text-fg-muted">Indus Retail · Karachi</p>
      <div className="mt-2 h-1.5 rounded-full bg-subtle"><div className="h-1.5 w-1/2 rounded-full bg-fg-subtle" /></div>
    </div>
  </div>
);

export const HeroDevices: React.FC = () => {
  const reduce = useReducedMotion();
  const laptop = useFitScale(SCREEN_W);
  const phone = useFitScale(PHONE_W);

  // Tilted back at the top of the page, flat once the visitor has scrolled ~420 px.
  const { scrollY } = useScroll();
  const scrollTilt = useTransform(scrollY, [0, 420], [22, 0], { clamp: true });
  const scrollScale = useTransform(scrollY, [0, 420], [0.92, 1], { clamp: true });
  // A small lean towards the mouse.
  const mx = useMotionValue(0);
  const my = useMotionValue(0);
  const smx = useSpring(mx, { stiffness: 80, damping: 18 });
  const smy = useSpring(my, { stiffness: 80, damping: 18 });
  const rotateX = useTransform([scrollTilt, smy], ([t, y]: number[]) => t - y * 4);
  const rotateY = useTransform(smx, (x) => x * 6);
  const phoneY = useTransform(scrollY, [0, 420], [40, 0], { clamp: true });

  const onMove = (e: React.PointerEvent<HTMLDivElement>) => {
    if (reduce || e.pointerType !== 'mouse') return;
    const r = e.currentTarget.getBoundingClientRect();
    mx.set(((e.clientX - r.left) / r.width - 0.5) * 2);
    my.set(((e.clientY - r.top) / r.height - 0.5) * 2);
  };
  const onLeave = () => { mx.set(0); my.set(0); };

  return (
    <div
      role="img"
      aria-label="Example of the SkillForge app: the My journey page on a laptop, 3 of 5 steps done, resume score 74, and a job post on a phone showing you have 5 of 7 skills"
      className="relative mx-auto w-full max-w-5xl px-2 text-left sm:px-8"
      style={{ perspective: 1600 }}
      onPointerMove={onMove}
      onPointerLeave={onLeave}
    >
      <motion.div
        aria-hidden="true"
        initial={reduce ? false : { opacity: 0, y: 60 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 1, ease: [0.22, 1, 0.36, 1], delay: 0.5 }}
        style={reduce ? undefined : { rotateX, rotateY, scale: scrollScale, transformStyle: 'preserve-3d', transformOrigin: '50% 0%' }}
        className="relative"
      >
        {/* Laptop */}
        <div className="rounded-[18px] bg-[#1c1617] p-[1.2%] shadow-[0_40px_80px_-30px_rgb(20_10_12/0.45)] ring-1 ring-black/10 dark:ring-white/15">
          <div className="overflow-hidden rounded-[10px] bg-page">
            <div className="flex items-center gap-1.5 border-b border-line bg-soft px-3 py-2">
              <span className="h-2 w-2 rounded-full bg-line-strong" />
              <span className="h-2 w-2 rounded-full bg-line-strong" />
              <span className="h-2 w-2 rounded-full bg-line-strong" />
              <span className="ml-3 hidden rounded-md bg-subtle px-3 py-0.5 text-[10px] text-fg-subtle sm:block">skillforge.app/#dashboard</span>
            </div>
            <div ref={laptop.ref} className="relative w-full overflow-hidden" style={{ aspectRatio: `${SCREEN_W} / ${SCREEN_H}` }}>
              <div className="absolute left-0 top-0 origin-top-left" style={{ transform: `scale(${laptop.scale})` }}>
                <LaptopScreen />
              </div>
            </div>
          </div>
        </div>
        <div className="mx-auto h-3 w-[104%] -translate-x-[2%] rounded-b-2xl bg-gradient-to-b from-[#2a2223] to-[#120d0e]" />

        {/* Phone, in front of the laptop */}
        <motion.div
          className="absolute -bottom-[8%] right-[-2%] w-[21%] min-w-[96px] sm:right-[2%]"
          style={reduce ? undefined : { y: phoneY, translateZ: 70 }}
        >
          <div className="rounded-[22px] bg-[#1c1617] p-[5%] shadow-[0_30px_60px_-20px_rgb(20_10_12/0.55)] ring-1 ring-black/10 dark:ring-white/15">
            <div ref={phone.ref} className="relative w-full overflow-hidden rounded-[16px]" style={{ aspectRatio: `${PHONE_W} / ${PHONE_H}` }}>
              <div className="absolute left-0 top-0 origin-top-left" style={{ transform: `scale(${phone.scale})` }}>
                <PhoneScreen />
              </div>
              <span className="absolute left-1/2 top-[2.5%] h-[3.5%] w-[30%] -translate-x-1/2 rounded-full bg-[#1c1617]" />
            </div>
          </div>
        </motion.div>
      </motion.div>
      <p className="mt-12 text-center text-[12px] text-fg-subtle">Example screens. Company names are made up.</p>
    </div>
  );
};

export default HeroDevices;
