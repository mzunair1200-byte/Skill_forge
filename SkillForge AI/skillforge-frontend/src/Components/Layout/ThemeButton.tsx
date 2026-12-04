import React from 'react';
import { Moon, Sun } from 'lucide-react';
import { useTheme } from '../../utils/theme';
import { cx } from '../../utils/ui';

/** Round sun / moon button that switches light and dark theme (top bar of the landing page and the app). */
export const ThemeButton: React.FC<{ className?: string }> = ({ className }) => {
  const { isDark, toggleTheme } = useTheme();
  return (
    <button
      type="button"
      onClick={toggleTheme}
      aria-label={isDark ? 'Switch to light theme' : 'Switch to dark theme'}
      title={isDark ? 'Light theme' : 'Dark theme'}
      className={cx('flex h-9 w-9 items-center justify-center rounded-full text-fg-muted hover:bg-subtle hover:text-fg', className)}
    >
      {isDark ? <Sun size={16} aria-hidden="true" /> : <Moon size={16} aria-hidden="true" />}
    </button>
  );
};

export default ThemeButton;
