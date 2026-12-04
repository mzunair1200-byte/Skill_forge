import React from 'react';
import { motion, type Variants } from 'motion/react';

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

/** The hero headline: the words rise in one by one. Screen readers read the sentence as usual. */
export const HeroHeadline: React.FC<{ text: string; className?: string }> = ({ text, className }) => {
  const words = text.split(' ');
  return (
    <motion.h1 className={className} variants={headlineVariants} aria-label={text}>
      {words.map((word, i) => (
        <React.Fragment key={`${word}-${i}`}>
          <motion.span className="inline-block" variants={wordVariants} aria-hidden="true">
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
