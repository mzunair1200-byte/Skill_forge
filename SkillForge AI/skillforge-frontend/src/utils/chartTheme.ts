import { useEffect, useState } from 'react';

/** Fired on window when the light/dark theme changes, so charts can redraw. */
export const THEME_CHANGE_EVENT = 'skillforge:themechange';

/** Reads a theme colour (CSS variable from index.css) so charts match light and dark mode. */
export function themeColor(name: string, fallback: string): string {
  const value = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  return value || fallback;
}

/** Series colours for charts, most prominent first. */
export function chartSeriesColors(): string[] {
  return [
    themeColor('--sf-chart-1', '#18181b'),
    themeColor('--sf-chart-2', '#71717a'),
    themeColor('--sf-chart-3', '#a1a1aa'),
    themeColor('--sf-chart-4', '#3f3f46'),
    themeColor('--sf-chart-5', '#d4d4d8'),
  ];
}

/** Chart series colours that update when the theme changes. */
export function useChartColors(): string[] {
  const [colors, setColors] = useState<string[]>(() => chartSeriesColors());
  useEffect(() => {
    const update = () => setColors(chartSeriesColors());
    window.addEventListener(THEME_CHANGE_EVENT, update);
    return () => window.removeEventListener(THEME_CHANGE_EVENT, update);
  }, []);
  return colors;
}
