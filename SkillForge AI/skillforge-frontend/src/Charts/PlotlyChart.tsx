import React, { useEffect, useRef, useState } from 'react';
import { themeColor, THEME_CHANGE_EVENT } from '../utils/chartTheme';

type PlotlyModule = typeof import('plotly.js-dist-min').default;

// Plotly is bundled with the app (no CDN), so charts also work offline, e.g. during a demo.
// It is loaded lazily on first use to keep the initial page load small.
let plotlyPromise: Promise<PlotlyModule> | null = null;
function loadPlotly(): Promise<PlotlyModule> {
  if (!plotlyPromise) {
    plotlyPromise = import('plotly.js-dist-min').then((m) => m.default);
  }
  return plotlyPromise;
}

interface PlotlyChartProps {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  data: any[];
  layout?: Record<string, unknown>;
  config?: Record<string, unknown>;
  style?: React.CSSProperties;
  className?: string;
  chartId?: string;
}

export const PlotlyChart: React.FC<PlotlyChartProps> = ({
  data,
  layout = {},
  config = {},
  style = { width: '100%', height: '380px' },
  className = '',
  chartId,
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  // Bumped when the theme changes, so the chart redraws with the new colours.
  const [themeVersion, setThemeVersion] = useState(0);

  useEffect(() => {
    const onThemeChange = () => setThemeVersion((v) => v + 1);
    window.addEventListener(THEME_CHANGE_EVENT, onThemeChange);
    return () => window.removeEventListener(THEME_CHANGE_EVENT, onThemeChange);
  }, []);

  // Draw or update the chart whenever its inputs change.
  useEffect(() => {
    let cancelled = false;
    const container = containerRef.current;
    if (!container) return;

    const mergedLayout = {
      autosize: true,
      margin: { l: 50, r: 30, t: 40, b: 50, pad: 4 },
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: {
        family: 'Inter, system-ui, sans-serif',
        color: themeColor('--sf-fg-muted', '#52525b'),
        size: 12,
      },
      ...layout,
      xaxis: { gridcolor: themeColor('--sf-line', '#e4e4e7'), zerolinecolor: themeColor('--sf-line', '#e4e4e7'), ...(layout.xaxis as object) },
      yaxis: { gridcolor: themeColor('--sf-line', '#e4e4e7'), zerolinecolor: themeColor('--sf-line', '#e4e4e7'), ...(layout.yaxis as object) },
    };

    const mergedConfig = {
      responsive: true,
      displayModeBar: false,
      displaylogo: false,
      modeBarButtonsToRemove: ['lasso2d', 'select2d'],
      ...config,
    };

    loadPlotly()
      .then((Plotly) => {
        if (!cancelled) return Plotly.react(container, data, mergedLayout, mergedConfig);
      })
      .catch((err) => {
        console.warn('Plotly render error:', err);
        if (!cancelled) setLoadError('Chart could not be displayed.');
      });

    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [data, layout, config, themeVersion]);

  // Resize with the window, and free Plotly's resources when the chart is removed.
  useEffect(() => {
    const container = containerRef.current;
    const handleResize = () => {
      loadPlotly().then((Plotly) => {
        if (container) Plotly.Plots.resize(container);
      });
    };
    window.addEventListener('resize', handleResize);
    return () => {
      window.removeEventListener('resize', handleResize);
      if (container) loadPlotly().then((Plotly) => Plotly.purge(container));
    };
  }, []);

  if (loadError) {
    return (
      <div
        className={`flex items-center justify-center text-sm text-fg-muted ${className}`}
        style={{ minHeight: '120px', ...style }}
      >
        {loadError}
      </div>
    );
  }

  return (
    <div
      ref={containerRef}
      id={chartId}
      className={`relative ${className}`}
      style={{ minHeight: '260px', ...style }}
    />
  );
};

export default PlotlyChart;
