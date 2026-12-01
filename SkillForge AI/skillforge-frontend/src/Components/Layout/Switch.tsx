import React from 'react';
import { cx } from '../../utils/ui';

interface SwitchProps {
  label: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
  /** Tooltip with a longer explanation. */
  title?: string;
  className?: string;
}

/** On/off switch with its label (used in the sidebar for example data and dark theme). */
export const Switch: React.FC<SwitchProps> = ({ label, checked, onChange, title, className = '' }) => (
  <label
    title={title}
    className={cx('flex h-9 cursor-pointer items-center justify-between gap-3 rounded-lg px-3 text-[13px] text-fg-muted hover:bg-subtle', className)}
  >
    {label}
    <input type="checkbox" role="switch" checked={checked} onChange={(e) => onChange(e.target.checked)} className="peer sr-only" />
    <span
      aria-hidden="true"
      className="relative h-5 w-9 shrink-0 rounded-full bg-line-strong transition-colors peer-checked:bg-accent peer-focus-visible:outline-2 peer-focus-visible:outline-offset-2 peer-focus-visible:outline-fg after:absolute after:left-0.5 after:top-0.5 after:h-4 after:w-4 after:rounded-full after:bg-surface after:transition-transform peer-checked:after:translate-x-4"
    />
  </label>
);

export default Switch;
