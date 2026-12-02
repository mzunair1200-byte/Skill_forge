import { useEffect, useState } from 'react';

/** Shared motion settings (plan Phases E3/E6). Every animation is skipped when the user prefers reduced motion. */
export const MOTION = {
  countUpMs: 700,
  barMs: 600,
};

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
