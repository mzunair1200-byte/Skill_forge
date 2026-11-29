import React from 'react';
import { AlertCircle, RotateCw } from 'lucide-react';
import { Button } from '../UI/primitives';
import { cx } from '../../utils/ui';

interface ErrorAlertProps {
  title?: string;
  message: string;
  onRetry?: () => void;
  className?: string;
}

/** Error message with an optional "Try again" button. */
export const ErrorAlert: React.FC<ErrorAlertProps> = ({ title = 'Something went wrong', message, onRetry, className = '' }) => (
  <div role="alert" className={cx('flex flex-wrap items-start gap-3 rounded-2xl border border-danger/30 bg-danger-soft p-4', className)}>
    <AlertCircle size={20} className="mt-0.5 shrink-0 text-danger" aria-hidden="true" />
    <div className="min-w-0 flex-1">
      <p className="text-sm font-semibold text-danger">{title}</p>
      <p className="mt-0.5 text-sm text-fg">{message}</p>
    </div>
    {onRetry && (
      <Button variant="secondary" size="sm" onClick={onRetry}>
        <RotateCw size={14} aria-hidden="true" />
        Try again
      </Button>
    )}
  </div>
);

export default ErrorAlert;
