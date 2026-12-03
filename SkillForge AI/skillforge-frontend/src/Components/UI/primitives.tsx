import React from 'react';
import { cx, buttonClass, ButtonVariant, ButtonSize } from '../../utils/ui';
import { prefersReducedMotion, useCountUp, useMounted } from '../../utils/motion';

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
}

export const Button: React.FC<ButtonProps> = ({ variant = 'primary', size = 'md', className = '', type = 'button', ...rest }) => (
  <button type={type} className={buttonClass(variant, size, className)} {...rest} />
);

export const Card: React.FC<{ className?: string; children: React.ReactNode }> = ({ className = '', children }) => (
  <div className={cx('rounded-2xl border border-line bg-surface p-5 sm:p-7', className)}>{children}</div>
);

export type BadgeTone = 'neutral' | 'danger' | 'warning' | 'success' | 'solid' | 'outline';

const BADGE_TONES: Record<BadgeTone, string> = {
  neutral: 'bg-subtle text-fg-muted',
  danger: 'bg-danger-soft text-danger',
  warning: 'bg-warning-soft text-warning',
  success: 'bg-success-soft text-success',
  solid: 'bg-primary text-primary-fg',
  outline: 'border border-line-strong text-fg-muted',
};

export const Badge: React.FC<{ tone?: BadgeTone; className?: string; children: React.ReactNode }> = ({
  tone = 'neutral',
  className = '',
  children,
}) => (
  <span className={cx('inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-semibold whitespace-nowrap', BADGE_TONES[tone], className)}>
    {children}
  </span>
);

interface PageHeaderProps {
  eyebrow?: string;
  title: string;
  description?: string;
  actions?: React.ReactNode;
}

export const PageHeader: React.FC<PageHeaderProps> = ({ eyebrow, title, description, actions }) => (
  <header className="flex flex-wrap items-end justify-between gap-4">
    <div className="max-w-2xl">
      {eyebrow && <p className="mb-3 text-sm text-fg-muted">{eyebrow}</p>}
      <h1 className="text-3xl font-medium tracking-tight sm:text-[2.75rem] sm:leading-[1.1]">{title}</h1>
      {description && <p className="mt-3 text-base leading-relaxed text-fg-muted">{description}</p>}
    </div>
    {actions && <div className="flex flex-wrap gap-2">{actions}</div>}
  </header>
);

export const SectionTitle: React.FC<{ title: string; description?: string; action?: React.ReactNode }> = ({
  title,
  description,
  action,
}) => (
  <div className="mb-4 flex flex-wrap items-start justify-between gap-3">
    <div>
      <h2 className="text-base font-semibold">{title}</h2>
      {description && <p className="mt-1 text-sm text-fg-muted">{description}</p>}
    </div>
    {action}
  </div>
);

/** A number that counts up from 0 when it appears (Phase E6). Screen readers get the final number only. */
export const CountUp: React.FC<{ value: number; suffix?: string; className?: string }> = ({ value, suffix = '', className = '' }) => {
  const shown = useCountUp(value);
  return (
    <span className={className}>
      <span aria-hidden="true">{Math.round(shown)}{suffix}</span>
      <span className="sr-only">{Math.round(value)}{suffix}</span>
    </span>
  );
};

/** Horizontal 0–100 bar. Grows from 0 when it first appears and slides to new values (Phase E6). */
export const ProgressBar: React.FC<{ value: number; label: string; className?: string }> = ({ value, label, className = '' }) => {
  const mounted = useMounted();
  const width = Math.max(0, Math.min(100, value));
  return (
    <div
      role="progressbar"
      aria-label={label}
      aria-valuenow={Math.round(value)}
      aria-valuemin={0}
      aria-valuemax={100}
      className={cx('h-2 w-full overflow-hidden rounded-full bg-subtle', className)}
    >
      <div
        className="h-full origin-left rounded-full bg-accent motion-safe:transition-[width] motion-safe:duration-[600ms] motion-safe:ease-[cubic-bezier(0.22,1,0.36,1)]"
        style={{ width: `${mounted || prefersReducedMotion() ? width : 0}%` }}
      />
    </div>
  );
};

export const SelectField: React.FC<
  React.SelectHTMLAttributes<HTMLSelectElement> & { label: string; hideLabel?: boolean }
> = ({ label, hideLabel, id, className = '', children, ...rest }) => {
  const selectId = id ?? `select-${label.replace(/\s+/g, '-').toLowerCase()}`;
  return (
    <div className={cx('flex flex-col gap-1.5', className)}>
      <label htmlFor={selectId} className={hideLabel ? 'sr-only' : 'text-sm font-medium'}>
        {label}
      </label>
      <select
        id={selectId}
        className="h-11 rounded-xl border border-line-strong bg-surface px-3 text-sm text-fg"
        {...rest}
      >
        {children}
      </select>
    </div>
  );
};

