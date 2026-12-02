import React, { useEffect, useMemo, useState } from 'react';
import PlotlyChart from '../../Charts/PlotlyChart';
import { SkillGapItem, SkillGapStatus } from '../../API_Client/types';
import { Card, SectionTitle } from '../UI/primitives';
import { categoryLabel } from '../../utils/labels';
import { THEME_CHANGE_EVENT, themeColor } from '../../utils/chartTheme';
import { prefersReducedMotion } from '../../utils/motion';

interface GapCategoryChartProps {
  items: SkillGapItem[];
  className?: string;
}

// Same colours as the match bar above it: have = primary, partly = soft amber, missing = grey.
const SERIES: Array<{ status: SkillGapStatus; label: string; color: [string, string] }> = [
  { status: 'matched', label: 'You have', color: ['--sf-primary', '#18181b'] },
  { status: 'partial', label: 'Partly there', color: ['--sf-warning-fill', '#fcd34d'] },
  { status: 'missing', label: 'Missing', color: ['--sf-line-strong', '#d4d4d8'] },
];

/** Skills by category (plan Phase E3): one stacked bar per category, so users see where their gaps cluster. */
export const GapCategoryChart: React.FC<GapCategoryChartProps> = ({ items, className = '' }) => {
  const [themeVersion, setThemeVersion] = useState(0);
  useEffect(() => {
    const bump = () => setThemeVersion((v) => v + 1);
    window.addEventListener(THEME_CHANGE_EVENT, bump);
    return () => window.removeEventListener(THEME_CHANGE_EVENT, bump);
  }, []);

  const { data, height } = useMemo(() => {
    const byCategory = new Map<string, Record<SkillGapStatus, string[]>>();
    for (const item of items) {
      const key = categoryLabel(item.category);
      if (!byCategory.has(key)) byCategory.set(key, { matched: [], partial: [], missing: [] });
      byCategory.get(key)![item.status].push(item.skill_name);
    }
    // Categories with the most gaps at the top (Plotly draws the first y value at the bottom).
    const categories = [...byCategory.entries()]
      .sort(([, a], [, b]) => a.missing.length + a.partial.length - (b.missing.length + b.partial.length))
      .map(([name]) => name);
    const traces = SERIES.map((s) => ({
      type: 'bar',
      orientation: 'h',
      name: s.label,
      y: categories,
      x: categories.map((c) => byCategory.get(c)![s.status].length),
      customdata: categories.map((c) => byCategory.get(c)![s.status].join(', ') || 'none'),
      marker: { color: themeColor(s.color[0], s.color[1]) },
      hovertemplate: `${s.label}: %{customdata}<extra></extra>`,
    }));
    return { data: traces, height: Math.max(180, categories.length * 44 + 70) };
    // themeVersion: re-read the colours after a theme change
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [items, themeVersion]);

  const layout = useMemo(
    () => ({
      barmode: 'stack',
      margin: { l: 10, r: 10, t: 10, b: 30 },
      xaxis: { dtick: 1 },
      yaxis: { automargin: true, ticksuffix: '  ' },
      legend: { orientation: 'h', y: -0.18, traceorder: 'normal' },
      transition: prefersReducedMotion() ? undefined : { duration: 500, easing: 'cubic-out' },
    }),
    []
  );

  return (
    <Card className={className}>
      <SectionTitle
        title="Your skills by area"
        description="Number of skills in each area: what you have, what is partly there and what is missing. Hover a bar to see the skills."
      />
      <PlotlyChart data={data} layout={layout} style={{ width: '100%', height: `${height}px` }} chartId="gap-categories" />
      <p className="sr-only">
        {/* Text version of the chart for screen readers. */}
        {data.map((t) => `${t.name}: ${t.y.map((c, i) => `${c} ${t.x[i]}`).join(', ')}.`).join(' ')}
      </p>
    </Card>
  );
};

export default GapCategoryChart;
