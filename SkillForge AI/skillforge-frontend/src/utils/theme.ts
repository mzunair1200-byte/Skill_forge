import { useState } from 'react';
import { THEME_CHANGE_EVENT } from './chartTheme';

/** Light/dark theme: reads the current theme and switches it (saved in localStorage `skillforge_theme`). */
export function useTheme(): { isDark: boolean; toggleTheme: () => void } {
  const [isDark, setIsDark] = useState(() => document.documentElement.getAttribute('data-theme') === 'dark');

  const toggleTheme = () => {
    const next = !isDark;
    setIsDark(next);
    try {
      localStorage.setItem('skillforge_theme', next ? 'dark' : 'light');
    } catch {
      // Storage can be unavailable (private mode); the theme then just isn't remembered.
    }
    if (next) document.documentElement.setAttribute('data-theme', 'dark');
    else document.documentElement.removeAttribute('data-theme');
    window.dispatchEvent(new Event(THEME_CHANGE_EVENT));
  };

  return { isDark, toggleTheme };
}
