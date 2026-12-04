import { useEffect, useState, type CSSProperties } from 'react';

/**
 * Shared motion settings (plan Phases E3/E6), the same numbers as the CSS tokens in index.css
 * (--sf-dur-fast 150 ms, --sf-dur 320 ms, --sf-dur-slow 600 ms, --sf-ease-out). Every animation is skipped when
 * the user prefers reduced motion. Nothing but the resume agents runs longer than ~600 ms.
 */
export const MOTION = {
  fastMs: 150,
  baseMs: 320,
  countUpMs: 700,
  barMs: 600,
};

/** Style for an item of an `.sf-stagger` list: items rise in one after another (35 ms apart, capped). */
export function staggerStyle(index: number): CSSProperties {
  return { ['--sf-i' as string]: index } as CSSProperties;
}

const QUERY = '(prefers-reduced-motion: reduce)';

export function prefersReducedMotion(): boolean {
  return typeof window !== 'undefined' && !!window.matchMedia && window.matchMedia(QUERY).matches;
}

/** Counts from 0 up to `target` once (and again when the target changes). Reduced motion: shows the number at once. */
export function useCountUp(target: number, durationMs: number = MOTION.countUpMs): number {
  const reduced = prefersReducedMotion();
  const [value, setValue] = useState(0);

  useEffect(() => {
    if (reduced) return;
    let frame = 0;
    const start = performance.now();
    const tick = (now: number) => {
      const t = Math.min(1, (now - start) / durationMs);
      const eased = 1 - Math.pow(1 - t, 3); // ease-out
      setValue(target * eased);
      if (t < 1) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [target, durationMs, reduced]);

  return reduced ? target : value;
}

/** False on the first paint, true right after: lets bars grow from 0 with a CSS transition. */
export function useMounted(): boolean {
  const [mounted, setMounted] = useState(false);
  useEffect(() => {
    const frame = requestAnimationFrame(() => setMounted(true));
    return () => cancelAnimationFrame(frame);
  }, []);
  return mounted;
}

/* ---- Phase M1: "someone is building this page" ---------------------------------------------------------------- */

/** Fired by the "Replay" button: the page builds itself again (titles type in again). */
export const BUILD_REPLAY_EVENT = 'skillforge:build-replay';

/** True when pages should build themselves: always, unless the user's system asks for reduced motion. */
export function useBuildMotion(): boolean {
  const [on, setOn] = useState(() => !prefersReducedMotion());
  useEffect(() => {
    const media = window.matchMedia ? window.matchMedia(QUERY) : null;
    const update = () => setOn(!prefersReducedMotion());
    media?.addEventListener('change', update);
    return () => media?.removeEventListener('change', update);
  }, []);
  return on;
}
