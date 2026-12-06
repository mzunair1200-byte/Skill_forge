import React, { useEffect, useRef, useState } from 'react';
import { animate, motion, useAnimate, useInView, useReducedMotion, type Variants } from 'motion/react';

/*
 * Landing page animations (Phase M2) with Motion, the library formerly called Framer Motion (`motion/react`).
 * The landing page wraps everything in <MotionConfig reducedMotion="user">, so people who ask their system for
 * reduced motion get no movement (only fades). Everything plays once, when it first scrolls into view.
 */

const EASE = [0.22, 1, 0.36, 1] as const; // same curve as --sf-ease-out in index.css
const IN_VIEW = { once: true, amount: 0.25 } as const;

const listVariants: Variants = {
  hidden: {},
  show: { transition: { staggerChildren: 0.09, delayChildren: 0.05 } },
};

const itemVariants: Variants = {
  hidden: { opacity: 0, y: 28 },
  show: { opacity: 1, y: 0, transition: { duration: 0.6, ease: EASE } },
};

/** A block that fades and slides in when it scrolls into view (from below, or from the side with `x`). */
export const Reveal: React.FC<{ children: React.ReactNode; className?: string; delay?: number; x?: number }> = ({
  children,
  className,
  delay = 0,
  x = 0,
}) => (
  <motion.div
    className={className}
    initial={{ opacity: 0, x, y: x ? 0 : 28 }}
    whileInView={{ opacity: 1, x: 0, y: 0 }}
    viewport={IN_VIEW}
    transition={{ duration: 0.7, ease: EASE, delay }}
  >
    {children}
  </motion.div>
);

const LISTS = { ul: motion.ul, ol: motion.ol, div: motion.div };

/** A list whose items (StaggerItem) come in one after another when it scrolls into view. */
export const StaggerList: React.FC<{ as?: keyof typeof LISTS; className?: string; children: React.ReactNode }> = ({
  as = 'ul',
  className,
  children,
}) => {
  const Tag = LISTS[as];
  return (
    <Tag className={className} variants={listVariants} initial="hidden" whileInView="show" viewport={{ once: true, amount: 0.15 }}>
      {children}
    </Tag>
  );
};

/** One item of a StaggerList; lifts a little on hover when `lift` is set. */
export const StaggerItem: React.FC<{ className?: string; lift?: boolean; children: React.ReactNode }> = ({ className, lift, children }) => (
  <motion.li
    className={className}
    variants={itemVariants}
    whileHover={lift ? { y: -6, transition: { duration: 0.25, ease: EASE } } : undefined}
  >
    {children}
  </motion.li>
);

const heroVariants: Variants = {
  hidden: {},
  show: { transition: { staggerChildren: 0.12, delayChildren: 0.1 } },
};

const headlineVariants: Variants = {
  hidden: {},
  show: { transition: { staggerChildren: 0.06 } },
};

const wordVariants: Variants = {
  hidden: { opacity: 0, y: '0.5em' },
  show: { opacity: 1, y: 0, transition: { duration: 0.7, ease: EASE } },
};

/** The hero's text column: its children (HeroPart) come in one after another as soon as the page opens. */
export const HeroText: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <motion.div variants={heroVariants} initial="hidden" animate="show">
    {children}
  </motion.div>
);

/** One part of HeroText (paragraph, buttons, ticks). */
export const HeroPart: React.FC<{ className?: string; children: React.ReactNode }> = ({ className, children }) => (
  <motion.div className={className} variants={itemVariants}>
    {children}
  </motion.div>
);

/**
 * The hero headline: the words rise in one by one. Screen readers read the sentence as usual.
 * `accentFrom`: words from this index on are shown in the accent colour (idea from the user's Dribbble reference).
 */
export const HeroHeadline: React.FC<{ text: string; className?: string; accentFrom?: number }> = ({ text, className, accentFrom }) => {
  const words = text.split(' ');
  return (
    <motion.h1 className={className} variants={headlineVariants} aria-label={text}>
      {words.map((word, i) => (
        <React.Fragment key={`${word}-${i}`}>
          <motion.span className={accentFrom !== undefined && i >= accentFrom ? 'inline-block text-accent-text' : 'inline-block'} variants={wordVariants} aria-hidden="true">
            {word}
          </motion.span>
          {i < words.length - 1 && ' '}
        </React.Fragment>
      ))}
    </motion.h1>
  );
};

/** The hero picture: comes in a moment after the text, then floats gently. */
export const HeroFloat: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <motion.div
    initial={{ opacity: 0, y: 32, scale: 0.96 }}
    animate={{ opacity: 1, y: 0, scale: 1 }}
    transition={{ duration: 0.9, ease: EASE, delay: 0.35 }}
  >
    <motion.div animate={{ y: [0, -10, 0] }} transition={{ duration: 6, ease: 'easeInOut', repeat: Infinity, delay: 1.3 }}>
      {children}
    </motion.div>
  </motion.div>
);

/** A background photo that slowly zooms out when its section scrolls into view. */
export const ZoomOutBackground: React.FC<{ className?: string; children: React.ReactNode }> = ({ className, children }) => (
  <motion.div
    className={className}
    initial={{ scale: 1.12 }}
    whileInView={{ scale: 1 }}
    viewport={{ once: true, amount: 0.3 }}
    transition={{ duration: 1.6, ease: EASE }}
  >
    {children}
  </motion.div>
);

/** A number that counts up from 0 when it scrolls into view (once). Screen readers get the final value. */
export const CountUpInView: React.FC<{ value: number; suffix?: string; className?: string }> = ({ value, suffix = '', className }) => {
  const ref = useRef<HTMLSpanElement>(null);
  const inView = useInView(ref, { once: true, amount: 0.6 });
  const reduce = useReducedMotion();
  const [shown, setShown] = useState(reduce ? value : 0);
  useEffect(() => {
    if (!inView || reduce) return;
    const controls = animate(0, value, { duration: 1.4, ease: EASE, onUpdate: (v) => setShown(Math.round(v)) });
    return () => controls.stop();
  }, [inView, reduce, value]);
  const text = `${(reduce ? value : shown).toLocaleString('en-US')}${suffix}`;
  return (
    <span ref={ref} className={className} aria-label={`${value.toLocaleString('en-US')}${suffix}`}>
      <span aria-hidden="true">{text}</span>
    </span>
  );
};

// Simple line icons (24 x 24) that draw themselves; idea from the user's Dribbble reference video.
const ICON_PATHS = {
  briefcase: ['M4 8h16v11H4z', 'M9 8V5.5h6V8', 'M4 13h16'],
  route: ['M6 19a2 2 0 1 0 0-4 2 2 0 0 0 0 4z', 'M8 17h7a3 3 0 0 0 0-6H9a3 3 0 0 1 0-6h7', 'M16 3l3 2-3 2'],
  question: ['M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z', 'M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .9-1 1.7', 'M12 16.8v.2'],
  summit: ['M3 20l6.5-10 3.5 5 2.5-3.5L21 20z', 'M9.5 10V4', 'M9.5 4.2l4 1.4-4 1.4'],
} as const;

/** A line icon that draws itself in the accent colour when it scrolls into view. Decorative. */
export const DrawIcon: React.FC<{ name: keyof typeof ICON_PATHS; className?: string }> = ({ name, className = 'h-10 w-10' }) => (
  <motion.svg
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth={1.4}
    strokeLinecap="round"
    strokeLinejoin="round"
    aria-hidden="true"
    className={`text-accent-text ${className}`}
    initial="hidden"
    whileInView="show"
    viewport={{ once: true, amount: 0.8 }}
  >
    {ICON_PATHS[name].map((d, i) => (
      <motion.path
        key={d}
        d={d}
        variants={{
          hidden: { pathLength: 0, opacity: 0 },
          show: { pathLength: 1, opacity: 1, transition: { pathLength: { duration: 0.9, ease: EASE, delay: i * 0.25 }, opacity: { duration: 0.01, delay: i * 0.25 } } },
        }}
      />
    ))}
  </motion.svg>
);

/**
 * A cursor that glides to the hero's main button and "clicks" it once, a moment after the page opens (idea from the
 * user's Dribbble reference). Purely decorative: it never takes clicks and is not shown under reduced motion.
 * Put it inside a `relative` wrapper around the button; `onPress` lets the button squeeze at the click.
 */
export const HeroCursor: React.FC<{ onPress: () => void }> = ({ onPress }) => {
  const reduce = useReducedMotion();
  const [scope, run] = useAnimate();
  useEffect(() => {
    if (reduce || !scope.current) return;
    let cancelled = false;
    // One step after another, so the button squeezes exactly when the cursor arrives, even on a busy computer.
    (async () => {
      await run(scope.current, { opacity: 1 }, { duration: 0.3, delay: 1.6 });
      await run(scope.current, { x: 0, y: 0 }, { duration: 1.1, ease: EASE });
      if (cancelled) return;
      onPress();
      await run(scope.current, { scale: 0.82 }, { duration: 0.12 });
      await run(scope.current, { scale: 1 }, { duration: 0.15 });
      await run(scope.current, { opacity: 0 }, { duration: 0.5, delay: 0.5 });
    })().catch(() => undefined); // stopped when the page changes
    return () => {
      cancelled = true;
    };
  }, [reduce, run, scope, onPress]);
  if (reduce) return null;
  return (
    <motion.svg
      ref={scope}
      viewBox="0 0 24 24"
      aria-hidden="true"
      className="pointer-events-none absolute left-[62%] top-[58%] z-10 h-6 w-6 drop-shadow-md"
      initial={{ x: 220, y: 140, opacity: 0 }}
    >
      <path d="M5 3l14 7.5-6.2 1.6L10 18.5z" fill="var(--sf-fg)" stroke="var(--sf-page)" strokeWidth="1.4" strokeLinejoin="round" />
    </motion.svg>
  );
};
