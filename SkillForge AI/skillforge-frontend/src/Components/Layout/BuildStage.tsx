import React, { useCallback, useLayoutEffect, useRef, useState } from 'react';
import { MousePointer2, RotateCcw } from 'lucide-react';
import { cx } from '../../utils/ui';
import { BUILD_REPLAY_EVENT, useBuildMotion } from '../../utils/motion';

/*
 * Phase M1, "someone is building this page" (inspired by the saai.pro video the user shared, adapted to our theme):
 * every section of an app page is built in turn by a small team of named cursors, as in a shared design file.
 * A cursor moves to the section's top-left corner and drags out a selection box (real width × height), the
 * section appears inside it, the box lets go. Sections that appear later (results replacing a loader) are built
 * the same way. Only decoration: the overlay never takes clicks and nothing waits for it. Off under reduced motion
 * (then the page simply appears).
 */

const AGENTS = [
  { name: 'Layout', cursor: 'text-accent', tag: 'bg-accent-strong text-accent-fg', dot: 'bg-accent' },
  { name: 'Content', cursor: 'text-select', tag: 'bg-select text-select-fg', dot: 'bg-select' },
  { name: 'Polish', cursor: 'text-agent-3', tag: 'bg-agent-3 text-white dark:text-zinc-950', dot: 'bg-agent-3' },
];

const FIRST_MS = 140; // first drag starts
const STEP_MS = 210; // between two sections
const MOVE_MS = 240; // cursor travels to the next corner
const DRAG_MS = 300; // dragging the box out (23% of BOX_MS, see sf-select-box in index.css)
const BOX_MS = 1300; // whole life of a selection box
const REVEAL_AFTER_MS = 150; // the section starts to appear this long into the drag
const MAX_BOXES = 8; // sections on screen that get a box; the rest just appear
const STATUS_HOLD_MS = 3500; // "Page built · Replay" stays this long
const PAD_X = 24; // the overlay reaches this far past the page on each side (handles, labels) and clips the rest
const PAD_TOP = 16;

interface Box {
  id: number;
  x: number;
  y: number;
  w: number;
  h: number;
  delay: number;
  reveal: number;
  agent: number;
}

interface Cursor {
  x: number;
  y: number;
  shown: boolean;
  ms: number;
  /** Name tag on the left of the pointer (near the right edge, so it never sticks out of the page). */
  flip?: boolean;
}

interface Status {
  built: number;
  total: number;
  done: boolean;
}

const HIDDEN_CURSORS: Cursor[] = AGENTS.map((_, i) => ({ x: 120 + i * 160, y: -40, shown: false, ms: 0 }));

/** The page's sections: the children of its single root element (or of the stage when there are several roots). */
function sectionsOf(page: HTMLElement): HTMLElement[] {
  const root = page.children.length === 1 ? (page.firstElementChild as HTMLElement) : null;
  const list = root && root.children.length > 0 ? root.children : page.children;
  return Array.from(list) as HTMLElement[];
}

export const BuildStage: React.FC<{ pageKey: string; children: React.ReactNode }> = ({ pageKey, children }) => {
  const enabled = useBuildMotion();
  const stageRef = useRef<HTMLDivElement>(null);
  const pageRef = useRef<HTMLDivElement>(null);
  const timers = useRef<number[]>([]);
  const seen = useRef(new WeakSet<Element>());
  const nextId = useRef(0);
  const nextAgent = useRef(0);
  const runId = useRef(0);
  const [boxes, setBoxes] = useState<Box[]>([]);
  const [cursors, setCursors] = useState<Cursor[]>(HIDDEN_CURSORS);
  const [status, setStatus] = useState<Status | null>(null);

  const later = (ms: number, fn: () => void) => {
    timers.current.push(window.setTimeout(fn, Math.max(0, ms)));
  };

  const stageWidth = useRef(0);
  const moveCursor = (agent: number, patch: Partial<Cursor>) =>
    setCursors((all) =>
      all.map((c, i) => (i === agent ? { ...c, ...patch, flip: (patch.x ?? c.x) > stageWidth.current - 110 } : c))
    );

  /** Builds the given sections one after another. `restart` replays sections that were built before. */
  const build = useCallback((sections: HTMLElement[], restart = false) => {
    const stage = stageRef.current;
    if (!stage || sections.length === 0) return;
    const origin = stage.getBoundingClientRect();
    stageWidth.current = origin.width;
    const viewBottom = window.innerHeight;
    const jobs: Box[] = [];
    let lastReveal = 0;

    for (const el of sections) {
      seen.current.add(el);
      const r = el.getBoundingClientRect();
      const onScreen = r.width > 4 && r.height > 4 && r.top < viewBottom - 24 && r.bottom > 0 && jobs.length < MAX_BOXES;
      let reveal: number;
      if (onScreen) {
        const delay = FIRST_MS + jobs.length * STEP_MS;
        jobs.push({
          id: nextId.current++,
          x: r.left - origin.left,
          y: r.top - origin.top,
          w: r.width,
          h: r.height,
          delay,
          reveal: delay + REVEAL_AFTER_MS,
          agent: nextAgent.current++ % AGENTS.length,
        });
        reveal = delay + REVEAL_AFTER_MS;
      } else {
        reveal = lastReveal + 60; // below the fold: just appears
      }
      lastReveal = reveal;
      if (restart) {
        el.classList.remove('sf-build');
        void el.offsetWidth; // restart the CSS animation
      }
      el.style.setProperty('--sf-build-delay', `${reveal}ms`);
      el.style.setProperty('--sf-reveal-at', `${reveal + 120}ms`);
      el.classList.add('sf-build');
    }
    if (jobs.length === 0) return;

    const run = ++runId.current;
    setBoxes((all) => [...all, ...jobs]);
    setStatus((s) => ({ built: s && !s.done ? s.built : 0, total: (s && !s.done ? s.total : 0) + jobs.length, done: false }));

    for (const job of jobs) {
      const dragTo = Math.min(job.y + job.h, viewBottom - origin.top - 16);
      later(job.delay - MOVE_MS, () => moveCursor(job.agent, { x: job.x, y: job.y, shown: true, ms: MOVE_MS }));
      later(job.delay, () => moveCursor(job.agent, { x: job.x + job.w, y: dragTo, ms: DRAG_MS }));
      later(job.delay + DRAG_MS, () => setStatus((s) => (s ? { ...s, built: Math.min(s.total, s.built + 1) } : s)));
    }
    const last = jobs[jobs.length - 1].delay;
    const ids = new Set(jobs.map((j) => j.id));
    later(last + DRAG_MS + 450, () => {
      if (run !== runId.current) return;
      setCursors((all) => all.map((c) => ({ ...c, x: c.x + 14, y: c.y + 10, shown: false, ms: 400 })));
      setStatus((s) => (s ? { ...s, built: s.total, done: true } : s));
    });
    later(last + BOX_MS + 100, () => setBoxes((all) => all.filter((b) => !ids.has(b.id))));
    later(last + DRAG_MS + 450 + STATUS_HOLD_MS, () => {
      if (run === runId.current) setStatus(null);
    });
  }, []);

  // Every page change: back to the top (the "next step" buttons used to leave the new page scrolled down), then
  // build the sections on screen and keep watching for sections that appear later.
  useLayoutEffect(() => {
    window.scrollTo(0, 0);
    const page = pageRef.current;
    if (!enabled || !page) return;
    seen.current = new WeakSet();
    build(sectionsOf(page));

    const observer = new MutationObserver(() => {
      observer.disconnect();
      watch();
      const fresh = sectionsOf(page).filter((el) => !seen.current.has(el));
      if (fresh.length > 0) build(fresh);
    });
    const watch = () => {
      observer.observe(page, { childList: true });
      if (page.children.length === 1) observer.observe(page.firstElementChild as Element, { childList: true });
    };
    watch();

    const replay = () => {
      window.scrollTo(0, 0);
      build(sectionsOf(page), true);
    };
    window.addEventListener(BUILD_REPLAY_EVENT, replay);

    const pending = timers.current;
    return () => {
      observer.disconnect();
      window.removeEventListener(BUILD_REPLAY_EVENT, replay);
      pending.forEach((t) => window.clearTimeout(t));
      timers.current = [];
      runId.current += 1;
      setBoxes([]);
      setCursors(HIDDEN_CURSORS);
      setStatus(null);
    };
  }, [pageKey, enabled, build]);

  return (
    <div ref={stageRef} className="relative">
      <div ref={pageRef} key={pageKey}>
        {children}
      </div>

      {enabled && (
        <div
          className="pointer-events-none absolute z-20 overflow-hidden"
          style={{ left: -PAD_X, right: -PAD_X, top: -PAD_TOP, bottom: -48 }}
          aria-hidden="true"
        >
          <div className="absolute" style={{ left: PAD_X, top: PAD_TOP }}>
            {/* the wireframe: each section's outline is there at once, until its content arrives */}
            {boxes.map((b) => (
              <div
                key={`wire-${b.id}`}
                className="sf-wire absolute flex flex-col gap-2 rounded-xl border border-dashed border-line-strong bg-soft p-4"
                style={{ left: b.x, top: b.y, width: b.w, height: b.h, animationDelay: `${b.reveal}ms` }}
              >
                <span className="h-2 w-1/4 max-w-40 rounded-full bg-line" />
                <span className="h-2 w-2/5 max-w-72 rounded-full bg-line" />
              </div>
            ))}
            {boxes.map((b) => (
              <div
                key={b.id}
                className="sf-build-box absolute"
                style={{ left: b.x, top: b.y, width: b.w, height: b.h, animationDelay: `${b.delay}ms`, ['--sf-box-ms' as string]: `${BOX_MS}ms` }}
              >
                <div className="absolute inset-0 rounded-md border-[1.5px] border-select bg-select/[0.04]" />
                {['-left-[4px] -top-[4px]', '-right-[4px] -top-[4px]', '-bottom-[4px] -left-[4px]', '-bottom-[4px] -right-[4px]'].map((pos) => (
                  <span key={pos} className={cx('absolute h-2 w-2 rounded-[2px] border-[1.5px] border-select bg-surface', pos)} />
                ))}
                <span className="absolute -bottom-7 left-1/2 -translate-x-1/2 whitespace-nowrap rounded bg-select px-1.5 font-mono text-[10px] leading-5 text-select-fg">
                  {Math.round(b.w)} × {Math.round(b.h)}
                </span>
              </div>
            ))}

            {cursors.map((c, i) => (
              <div
                key={AGENTS[i].name}
                className="sf-build-cursor absolute left-0 top-0"
                style={{
                  transform: `translate(${c.x - 3}px, ${c.y - 2}px)`,
                  opacity: c.shown ? 1 : 0,
                  transitionDuration: `${c.ms}ms`,
                }}
              >
                <MousePointer2 size={18} className={cx('drop-shadow', AGENTS[i].cursor)} fill="currentColor" />
                <span
                  className={cx(
                    'absolute top-4 whitespace-nowrap rounded-full px-2 py-0.5 text-[11px] font-medium shadow-sm',
                    c.flip ? 'right-3' : 'left-3.5',
                    AGENTS[i].tag
                  )}
                >
                  {AGENTS[i].name}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {enabled && status && (
        <div className="fixed bottom-4 right-4 z-30 flex items-center gap-3 rounded-full border border-line bg-surface/95 py-1.5 pl-3 pr-1.5 text-xs text-fg-muted shadow-lg backdrop-blur motion-safe:animate-[sf-rise_320ms_var(--sf-ease-out)_both]">
          <span className="flex -space-x-1" aria-hidden="true">
            {AGENTS.map((a) => (
              <span key={a.name} className={cx('h-2.5 w-2.5 rounded-full ring-2 ring-surface', a.dot)} />
            ))}
          </span>
          {status.done ? (
            <>
              <span>Page built</span>
              <button
                type="button"
                onClick={() => window.dispatchEvent(new Event(BUILD_REPLAY_EVENT))}
                className="pointer-events-auto flex items-center gap-1 rounded-full px-2.5 py-1 font-medium text-fg hover:bg-subtle"
              >
                <RotateCcw size={12} aria-hidden="true" />
                Replay
              </button>
            </>
          ) : (
            <span className="pr-2 tabular-nums">
              Building this page · {status.built} of {status.total}
            </span>
          )}
        </div>
      )}
    </div>
  );
};

export default BuildStage;
