import React from 'react';
import { MousePointer2 } from 'lucide-react';
import { cx } from '../../utils/ui';

interface AgentLoaderProps {
  /** What the server is doing right now, e.g. "Comparing your skills with Data Scientist". */
  message: string;
  /** Short names of the steps this request really runs (shown on the cursors), up to 3. */
  agents: string[];
}

// Wireframe of a result page: [left %, top %, width %, height %].
const BOXES: Array<[number, number, number, number]> = [
  [4, 6, 52, 16],
  [62, 6, 34, 34],
  [4, 30, 52, 10],
  [4, 48, 92, 18],
  [4, 74, 44, 18],
  [52, 74, 44, 18],
];

const CURSOR_TONES = ['text-accent', 'text-fg', 'text-fg-subtle'];

/**
 * Loading view for the AI steps (Phase E6, inspired by saai.pro's cursor agents, not copied): small named
 * cursors draw selection boxes over a wireframe of the result while the real request runs. It shows only that the
 * work is in progress (no fake percentages); the names are the real steps of that request. Under reduced motion
 * it is a still picture with the same text.
 */
export const AgentLoader: React.FC<AgentLoaderProps> = ({ message, agents }) => (
  <div className="flex flex-col gap-4" role="status" aria-live="polite">
    <div className="relative h-64 overflow-hidden rounded-2xl border border-line bg-soft sm:h-72" aria-hidden="true">
      {BOXES.map(([left, top, width, height], i) => (
        <div
          key={i}
          className="absolute rounded-lg border border-dashed border-line-strong bg-surface/60"
          style={{ left: `${left}%`, top: `${top}%`, width: `${width}%`, height: `${height}%` }}
        >
          {/* the selection box an agent draws, with corner handles and a size label */}
          <div className="sf-agent-box absolute -inset-1 rounded-[10px] border border-accent" style={{ animationDelay: `${i * 400}ms` }}>
            {['-left-1 -top-1', '-right-1 -top-1', '-bottom-1 -left-1', '-bottom-1 -right-1'].map((pos) => (
              <span key={pos} className={cx('absolute h-2 w-2 rounded-[2px] border border-accent bg-surface', pos)} />
            ))}
            <span className="absolute bottom-1.5 right-1.5 rounded bg-accent px-1 font-mono text-[9px] leading-4 text-white dark:text-zinc-950">
              {Math.round(width * 9.6)} × {Math.round(height * 2.8)}
            </span>
          </div>
        </div>
      ))}
      {agents.slice(0, 3).map((name, i) => (
        <div
          key={name}
          className={cx('absolute flex items-start', `sf-agent-${i + 1}`)}
          style={{ left: `${[6, 70, 78][i]}%`, top: `${[10, 48, 20][i]}%` }}
        >
          <MousePointer2 size={16} className={cx('drop-shadow-sm', CURSOR_TONES[i])} fill="currentColor" />
          <span
            className={cx(
              'ml-0.5 mt-3 whitespace-nowrap rounded-full px-2 py-0.5 text-[10px] font-medium shadow-sm',
              i === 0 ? 'bg-accent text-white dark:text-zinc-950' : 'bg-primary text-primary-fg'
            )}
          >
            {name}
          </span>
        </div>
      ))}
    </div>
    <p className="text-sm text-fg-muted">
      {message}
      <span className="motion-safe:animate-[sf-blink_1s_steps(1)_infinite]">…</span>
    </p>
  </div>
);

export default AgentLoader;
