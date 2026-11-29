import React from 'react';
import { ArrowRight } from 'lucide-react';
import { buttonClass } from '../../utils/ui';
import type { PageId } from '../Layout/AppShell';

interface StepFooterProps {
  text: string;
  actionLabel: string;
  target: PageId;
  onNavigate: (page: PageId) => void;
}

/** "What's next" bar at the bottom of a journey page. */
export const StepFooter: React.FC<StepFooterProps> = ({ text, actionLabel, target, onNavigate }) => (
  <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-line bg-soft p-5">
    <p className="text-sm text-fg-muted">{text}</p>
    <button type="button" onClick={() => onNavigate(target)} className={buttonClass('primary', 'md')}>
      {actionLabel}
      <ArrowRight size={16} aria-hidden="true" />
    </button>
  </div>
);

export default StepFooter;
