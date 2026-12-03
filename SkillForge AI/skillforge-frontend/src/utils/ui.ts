// Small helpers for building Tailwind class names.

/** Joins class names, skipping empty values. */
export function cx(...classes: Array<string | false | null | undefined>): string {
  return classes.filter(Boolean).join(' ');
}

export type ButtonVariant = 'primary' | 'secondary' | 'ghost' | 'danger' | 'inverse' | 'onPhoto';
export type ButtonSize = 'sm' | 'md' | 'lg';

const BUTTON_VARIANTS: Record<ButtonVariant, string> = {
  /** Main action: the orange accent. */
  primary: 'bg-accent-strong text-accent-fg hover:bg-accent-hover',
  secondary: 'border border-line-strong bg-surface text-fg hover:bg-subtle',
  ghost: 'text-fg-muted hover:bg-subtle hover:text-fg',
  danger: 'border border-danger/40 bg-surface text-danger hover:bg-danger-soft',
  inverse: 'bg-inverse-fg text-inverse hover:opacity-90',
  /** Outlined light button for use on top of photos. */
  onPhoto: 'border border-white/50 text-white hover:bg-white/10',
};

const BUTTON_SIZES: Record<ButtonSize, string> = {
  sm: 'h-9 px-4 text-sm',
  md: 'h-11 px-5 text-sm',
  lg: 'h-12 px-6 text-[15px]',
};

export function buttonClass(variant: ButtonVariant = 'primary', size: ButtonSize = 'md', extra = ''): string {
  return cx(
    'inline-flex items-center justify-center gap-2 rounded-full font-medium whitespace-nowrap',
    // Press feedback (Phase E6): a small squeeze, off under reduced motion.
    'transition-[color,background-color,border-color,opacity,transform] duration-150 ease-out motion-safe:active:scale-[0.97]',
    'disabled:cursor-not-allowed disabled:opacity-50 disabled:active:scale-100',
    BUTTON_VARIANTS[variant],
    BUTTON_SIZES[size],
    extra
  );
}

export const inputClass =
  'h-11 w-full rounded-xl border border-line-strong bg-surface px-3 text-sm text-fg placeholder:text-fg-subtle';
