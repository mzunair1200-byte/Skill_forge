import React from 'react';
import { Inbox } from 'lucide-react';
import { Button } from '../UI/primitives';
import { cx } from '../../utils/ui';

interface EmptyStateProps {
  icon?: React.ReactNode;
  title: string;
  description: string;
  actionText?: string;
  onAction?: () => void;
  className?: string;
}

/** Shown when there is nothing to display yet, with an optional next action. */
export const EmptyState: React.FC<EmptyStateProps> = ({ icon, title, description, actionText, onAction, className = '' }) => (
  <div className={cx('flex flex-col items-center gap-3 rounded-2xl border border-dashed border-line-strong px-6 py-12 text-center', className)}>
    <div className="flex h-11 w-11 items-center justify-center rounded-full bg-subtle text-fg-muted">
      {icon ?? <Inbox size={20} aria-hidden="true" />}
    </div>
    <h3 className="text-base font-semibold">{title}</h3>
    <p className="max-w-md text-sm text-fg-muted">{description}</p>
    {actionText && onAction && (
      <Button onClick={onAction} className="mt-2">
        {actionText}
      </Button>
    )}
  </div>
);

export default EmptyState;
