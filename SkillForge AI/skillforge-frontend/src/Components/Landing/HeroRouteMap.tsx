import React from 'react';
import { motion, useReducedMotion } from 'motion/react';

/*
 * Landing hero picture: "the route from your resume". A contour map (the career is the summit), a resume lying on it
 * whose skills get marked as they are found, and a dotted trail that draws itself from the resume up to the career,
 * passing the skills still to learn. Replaces the Canva stock-style illustration (2026-12-04, user: "not generic").
 * Example values only (placeholder name Haiqa Waheed, user's choice 2026-12-04). One sequence on load; under reduced motion everything
 * is shown in its final state straight away.
 */

const W = 640;
const H = 480;
const EASE = [0.22, 1, 0.36, 1] as const;

// ---------- contour lines (fixed numbers, so the map is the same on every load) ----------

type Pt = [number, number];

/** A closed wobbly ring around (cx, cy), smoothed into cubic Bezier curves (Catmull-Rom). */
const ring = (cx: number, cy: number, r: number, phase: number): string => {
  const n = 40;
  const pts: Pt[] = [];
  for (let i = 0; i < n; i += 1) {
    const t = (i / n) * Math.PI * 2;
    const k = 1 + 0.1 * Math.sin(3 * t + phase) + 0.06 * Math.sin(5 * t + phase * 2.1) + 0.03 * Math.sin(8 * t + phase * 0.7);
    // stretched sideways a little, like a ridge
    pts.push([cx + Math.cos(t) * r * k * 1.18, cy + Math.sin(t) * r * k * 0.9]);
  }
  const f = (v: number) => v.toFixed(1);
  let d = `M${f(pts[0][0])} ${f(pts[0][1])}`;
  for (let i = 0; i < n; i += 1) {
    const p0 = pts[(i - 1 + n) % n];
    const p1 = pts[i];
    const p2 = pts[(i + 1) % n];
    const p3 = pts[(i + 2) % n];
    d += ` C${f(p1[0] + (p2[0] - p0[0]) / 6)} ${f(p1[1] + (p2[1] - p0[1]) / 6)} ${f(p2[0] - (p3[0] - p1[0]) / 6)} ${f(p2[1] - (p3[1] - p1[1]) / 6)} ${f(p2[0])} ${f(p2[1])}`;
  }
  return `${d}Z`;
};

const SUMMIT: Pt = [500, 118];
// Each ring drifts a little towards the lower left, so the slope is gentler on the side the trail climbs.
const MAIN_RINGS = [26, 52, 82, 114, 150, 190, 234, 282, 334].map((r, i) =>
  ring(SUMMIT[0] - i * 7, SUMMIT[1] + i * 9, r, 0.6 + i * 0.32),
);
const SIDE_RINGS = [22, 46, 74].map((r, i) => ring(78 - i * 3, 70 + i * 4, r, 2.4 + i * 0.4));

// ---------- the trail ----------

const START: Pt = [280, 388];
const STOPS: { at: Pt; label: string; side: 'left' | 'right' }[] = [
  { at: [418, 340], label: 'Statistics', side: 'right' },
  { at: [388, 222], label: 'Machine learning', side: 'left' },
  { at: [458, 168], label: 'Model deployment', side: 'left' },
];
const TRAIL: Pt[] = [START, ...STOPS.map((s) => s.at), [SUMMIT[0] - 6, SUMMIT[1] + 26]];

/** Smooth open curve through the trail points. */
const trailPath = (() => {
  const p = TRAIL;
  const f = (v: number) => v.toFixed(1);
  let d = `M${f(p[0][0])} ${f(p[0][1])}`;
  for (let i = 0; i < p.length - 1; i += 1) {
    const p0 = p[Math.max(i - 1, 0)];
    const p1 = p[i];
    const p2 = p[i + 1];
    const p3 = p[Math.min(i + 2, p.length - 1)];
    d += ` C${f(p1[0] + (p2[0] - p0[0]) / 5)} ${f(p1[1] + (p2[1] - p0[1]) / 5)} ${f(p2[0] - (p3[0] - p1[0]) / 5)} ${f(p2[1] - (p3[1] - p1[1]) / 5)} ${f(p2[0])} ${f(p2[1])}`;
  }
  return d;
})();

// ---------- timing (seconds after the page opens) ----------

const T_MAP = 0.3;
const T_MARK = 1.0; // first skill marked on the resume
const MARK_STEP = 0.22;
const RESUME_SKILLS = ['Python', 'Pandas', 'SQL', 'React', 'Git'];
const T_TRAIL = T_MARK + RESUME_SKILLS.length * MARK_STEP + 0.25;
const TRAIL_DUR = 1.9;
const stopAt = (i: number) => T_TRAIL + (TRAIL_DUR * (i + 1)) / (STOPS.length + 1);
const T_SUMMIT = T_TRAIL + TRAIL_DUR;

const pct = (v: number, of: number) => `${(v / of) * 100}%`;

/** Font size that scales with the picture (container query units), with a floor for small phones. */
const size = (cqw: number, min: number) => ({ fontSize: `max(${min}px, ${cqw}cqw)` });

export const HeroRouteMap: React.FC = () => {
  const reduce = useReducedMotion();
  const appear = (delay: number, y = 8) =>
    reduce
      ? { initial: false as const }
      : {
          initial: { opacity: 0, y },
          animate: { opacity: 1, y: 0 },
          transition: { duration: 0.5, ease: EASE, delay },
        };

  return (
    <div
      role="img"
      aria-label="Example: a resume on a contour map. The skills it lists are marked, and a dotted trail climbs from the resume past Statistics, Machine learning and Model deployment to the Data Scientist career at the summit."
      className="relative aspect-[4/3] w-full overflow-hidden rounded-3xl border border-line bg-soft [container-type:inline-size]"
    >
      <svg viewBox={`0 0 ${W} ${H}`} className="absolute inset-0 h-full w-full" aria-hidden="true" preserveAspectRatio="xMidYMid slice">
        <defs>
          <mask id="sf-trail-mask" maskUnits="userSpaceOnUse" x="0" y="0" width={W} height={H}>
            <motion.path
              d={trailPath}
              fill="none"
              stroke="#fff"
              strokeWidth={14}
              strokeLinecap="round"
              initial={reduce ? false : { pathLength: 0 }}
              animate={{ pathLength: 1 }}
              transition={{ duration: TRAIL_DUR, ease: [0.45, 0, 0.25, 1], delay: T_TRAIL }}
            />
          </mask>
        </defs>

        {/* contour lines: every fourth one a little stronger, like index contours on a real map */}
        <motion.g
          fill="none"
          initial={reduce ? false : { opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 1.2, delay: T_MAP }}
        >
          {MAIN_RINGS.map((d, i) => (
            <path key={`m${i}`} d={d} className="stroke-line-strong" strokeWidth={i % 4 === 3 ? 1.6 : 1} opacity={i % 4 === 3 ? 1 : 0.75} />
          ))}
          {SIDE_RINGS.map((d, i) => (
            <path key={`s${i}`} d={d} className="stroke-line-strong" strokeWidth={1} opacity={0.6} />
          ))}
        </motion.g>

        {/* the trail: round dots, revealed by the mask as it draws */}
        <path
          d={trailPath}
          fill="none"
          className="stroke-accent"
          strokeWidth={4}
          strokeLinecap="round"
          strokeDasharray="0.1 11"
          mask="url(#sf-trail-mask)"
        />

        {/* trail start, on the resume's edge */}
        <motion.circle
          cx={START[0]}
          cy={START[1]}
          r={6}
          className="fill-accent"
          initial={reduce ? false : { scale: 0 }}
          animate={{ scale: 1 }}
          transition={{ duration: 0.35, ease: EASE, delay: T_TRAIL - 0.1 }}
        />

        {/* stops: skills still to learn */}
        {STOPS.map((s, i) => (
          <motion.g
            key={s.label}
            initial={reduce ? false : { scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ duration: 0.4, ease: EASE, delay: stopAt(i) }}
          >
            <circle cx={s.at[0]} cy={s.at[1]} r={8} className="fill-surface stroke-accent" strokeWidth={2.5} />
          </motion.g>
        ))}

        {/* summit flag */}
        <motion.g
          initial={reduce ? false : { scaleY: 0 }}
          animate={{ scaleY: 1 }}
          transition={{ duration: 0.5, ease: EASE, delay: T_SUMMIT - 0.1 }}
          style={{ originY: 1 }}
        >
          <line x1={SUMMIT[0]} y1={SUMMIT[1] + 30} x2={SUMMIT[0]} y2={SUMMIT[1] - 18} className="stroke-fg" strokeWidth={2.5} strokeLinecap="round" />
          <path d={`M${SUMMIT[0]} ${SUMMIT[1] - 18} L${SUMMIT[0] + 26} ${SUMMIT[1] - 9} L${SUMMIT[0]} ${SUMMIT[1]} Z`} className="fill-accent" />
        </motion.g>
      </svg>

      {/* stop labels */}
      {STOPS.map((s, i) => (
        <motion.span
          key={s.label}
          {...appear(stopAt(i) + 0.1, 4)}
          className="absolute -translate-y-1/2 whitespace-nowrap rounded-full border border-line bg-surface px-2.5 py-1 font-medium text-fg shadow-sm"
          style={{
            top: pct(s.at[1], H),
            ...(s.side === 'right' ? { left: pct(s.at[0] + 16, W) } : { right: pct(W - s.at[0] + 16, W) }),
            ...size(1.9, 9),
          }}
        >
          {s.label}
        </motion.span>
      ))}

      {/* the career at the summit */}
      <motion.div
        {...appear(T_SUMMIT + 0.15, 10)}
        className="absolute rounded-2xl border border-line bg-surface px-4 py-3 shadow-sm"
        style={{ right: pct(W - SUMMIT[0] + 22, W), top: pct(26, H) }}
      >
        <p className="font-medium leading-tight text-fg" style={size(2.6, 11)}>
          Data Scientist
        </p>
        <p className="mt-0.5 leading-tight text-fg-muted" style={size(1.9, 9)}>
          You have 9 of 14 skills
        </p>
      </motion.div>

      {/* the resume, lying on the map */}
      <motion.div
        initial={reduce ? false : { opacity: 0, y: 24, rotate: -7 }}
        animate={{ opacity: 1, y: 0, rotate: -4 }}
        transition={{ duration: 0.8, ease: EASE, delay: T_MAP + 0.1 }}
        className="absolute rounded-md border border-line bg-surface shadow-[0_18px_40px_-18px_rgba(24,24,27,0.35)]"
        style={{ left: pct(26, W), top: pct(258, H), width: pct(240, W), padding: '3.2cqw 3.4cqw' }}
      >
        <p className="whitespace-nowrap font-serif font-semibold leading-none text-fg" style={size(3, 10)}>
          Haiqa Waheed
        </p>
        <p className="mt-[0.9cqw] font-serif text-fg-muted" style={size(1.7, 7)}>
          BS Computer Science, 2025
        </p>
        <div className="mt-[2.2cqw] space-y-[1cqw]" aria-hidden="true">
          {[92, 78, 64].map((w) => (
            <div key={w} className="h-[0.9cqw] min-h-1 rounded-full bg-subtle" style={{ width: `${w}%` }} />
          ))}
        </div>
        <p className="mt-[2.4cqw] font-serif font-semibold text-fg" style={size(1.9, 8)}>
          Skills
        </p>
        <p className="mt-[0.8cqw] flex flex-wrap gap-x-[1.4cqw] gap-y-[0.6cqw] font-serif text-fg" style={size(1.9, 8)}>
          {RESUME_SKILLS.map((skill, i) => (
            <span key={skill} className="relative inline-block">
              <motion.span
                aria-hidden="true"
                className="absolute -inset-x-[0.4cqw] inset-y-[0.1em] -z-0 origin-left rounded-[2px] bg-accent/30"
                initial={reduce ? false : { scaleX: 0 }}
                animate={{ scaleX: 1 }}
                transition={{ duration: 0.28, ease: EASE, delay: T_MARK + i * MARK_STEP }}
              />
              <span className="relative">{skill}</span>
            </span>
          ))}
        </p>
        <div className="mt-[2.2cqw] space-y-[1cqw]" aria-hidden="true">
          {[84, 58].map((w) => (
            <div key={w} className="h-[0.9cqw] min-h-1 rounded-full bg-subtle" style={{ width: `${w}%` }} />
          ))}
        </div>
      </motion.div>
    </div>
  );
};

export default HeroRouteMap;
