import React, { useEffect, useMemo, useState } from 'react';
import { MapPin } from 'lucide-react';
import PlotlyChart from '../Charts/PlotlyChart';
import DisclaimerBanner from '../Components/Layout/DisclaimerBanner';
import ExampleDataNote from '../Components/Common/ExampleDataNote';
import LoadingSpinner from '../Components/Common/LoadingSpinner';
import ErrorAlert from '../Components/Common/ErrorAlert';
import { Badge, Card, PageHeader, SectionTitle, SelectField } from '../Components/UI/primitives';
import { useProfile } from '../context/ProfileContext';
import { useChartColors } from '../utils/chartTheme';
import * as api from '../API_Client/skillforgeApi';
import { PageId } from '../Components/Layout/AppShell';
import StepFooter from '../Components/Journey/StepFooter';
import { stepLabel } from '../utils/journey';
import { MarketLocationData, MarketOverviewData, MarketTrendPoint } from '../API_Client/types';

interface MarketAnalyticsPageProps {
  onNavigate: (page: PageId) => void;
}

export const MarketAnalyticsPage: React.FC<MarketAnalyticsPageProps> = ({ onNavigate }) => {
  const { roles, markMarketVisited } = useProfile();

  // Opening this page completes the last journey step.
  useEffect(() => {
    markMarketVisited();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  const colors = useChartColors();

  const [overview, setOverview] = useState<MarketOverviewData | null>(null);
  const [trends, setTrends] = useState<MarketTrendPoint[]>([]);
  const [locations, setLocations] = useState<MarketLocationData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [reloadKey, setReloadKey] = useState(0);

  const [field, setField] = useState('all');
  const [trendRole, setTrendRole] = useState('all');
  const [compareA, setCompareA] = useState('');
  const [compareB, setCompareB] = useState('');

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      setError(null);
      try {
        const [ov, tr, loc] = await Promise.all([
          api.getMarketOverview(field === 'all' ? undefined : field),
          api.getMarketTrends(trendRole),
          api.getMarketLocations(),
        ]);
        if (!active) return;
        setOverview(ov);
        setTrends(tr);
        setLocations(loc);
      } catch (err) {
        if (active) setError(err instanceof Error && err.message ? err.message : 'Job market data could not be loaded.');
      } finally {
        if (active) setLoading(false);
      }
    }
    load();
    return () => {
      active = false;
    };
  }, [field, trendRole, reloadKey]);

  const fields = Array.from(new Set(roles.map((r) => r.category))).filter(Boolean);
  const minRecords = overview?.data_limitation_notice.minimum_threshold_applied ?? 0;
  const rolesDemand = useMemo(() => overview?.roles_demand ?? [], [overview]);
  const roleA = rolesDemand.find((r) => r.role_id === compareA) ?? rolesDemand[0];
  const roleB = rolesDemand.find((r) => r.role_id === compareB) ?? rolesDemand[1];

  const roleChart = useMemo(
    () => [
      {
        x: rolesDemand.map((r) => r.role_title),
        y: rolesDemand.map((r) => r.openings),
        type: 'bar',
        marker: { color: colors[0] },
        hovertemplate: '%{x}<br>%{y:,} job posts<extra></extra>',
      },
    ],
    [rolesDemand, colors]
  );

  const skillChart = useMemo(() => {
    const skills = [...(overview?.top_skills ?? [])].sort((a, b) => a.frequency - b.frequency);
    return [
      {
        x: skills.map((s) => s.frequency),
        y: skills.map((s) => s.skill_name),
        type: 'bar',
        orientation: 'h',
        marker: { color: colors[0] },
        hovertemplate: '%{y}: in %{x}% of posts<extra></extra>',
      },
    ];
  }, [overview, colors]);

  const trendChart = useMemo(() => {
    const titles = Array.from(new Set(trends.map((t) => t.role_title)));
    return titles.map((title, i) => {
      const points = trends.filter((t) => t.role_title === title);
      return {
        x: points.map((p) => p.date),
        y: points.map((p) => p.index_value),
        type: 'scatter',
        mode: 'lines+markers',
        name: title,
        line: { color: colors[i % colors.length], width: 2.5 },
      };
    });
  }, [trends, colors]);

  const compareChart = useMemo(
    () =>
      roleA && roleB
        ? [roleA, roleB].map((r, i) => ({
            x: ['Job posts', 'Growth (%)'],
            y: [r.openings, r.growth_rate],
            name: r.role_title,
            type: 'bar',
            marker: { color: colors[i === 0 ? 0 : 2] },
          }))
        : [],
    [roleA, roleB, colors]
  );

  const layouts = useMemo(
    () => ({
      role: { margin: { l: 50, r: 10, t: 10, b: 90 }, xaxis: { tickangle: -20 }, yaxis: { title: { text: 'Job posts' } } },
      skill: { margin: { l: 120, r: 10, t: 10, b: 40 }, xaxis: { title: { text: '% of job posts' } } },
      trend: { margin: { l: 50, r: 10, t: 10, b: 40 }, yaxis: { title: { text: 'Demand (start = 100)' } }, legend: { orientation: 'h', y: -0.2 } },
      compare: { margin: { l: 50, r: 10, t: 10, b: 40 }, barmode: 'group', legend: { orientation: 'h', y: -0.15 } },
    }),
    []
  );

  return (
    <div className="flex flex-col gap-8">
      <PageHeader
        eyebrow={stepLabel('market')}
        title="Job market"
        description="Which roles and skills employers are hiring for, and how demand is changing over time."
        actions={
          <SelectField label="Field" value={field} onChange={(e) => setField(e.target.value)} className="min-w-52">
            <option value="all">All fields</option>
            {fields.map((f) => (
              <option key={f} value={f}>
                {f}
              </option>
            ))}
          </SelectField>
        }
      />

      <ExampleDataNote module="market" />

      {error && <ErrorAlert message={error} onRetry={() => setReloadKey((k) => k + 1)} />}

      {loading && !overview ? (
        <LoadingSpinner message="Loading job market data…" />
      ) : (
        overview && (
          <>
            <Card className="flex flex-wrap items-center gap-x-8 gap-y-3 bg-soft">
              <div>
                <p className="text-[13px] text-fg-muted">Job posts analysed</p>
                <p className="text-lg font-semibold">{overview.data_limitation_notice.total_records.toLocaleString()}</p>
              </div>
              <div>
                <p className="text-[13px] text-fg-muted">Time period</p>
                <p className="text-lg font-semibold">{overview.data_limitation_notice.period_covered}</p>
              </div>
              <div className="min-w-0 flex-1">
                <p className="text-[13px] text-fg-muted">Sources</p>
                <p className="text-sm font-medium">{overview.data_limitation_notice.sources.join(', ')}</p>
              </div>
              {minRecords > 0 && (
                <p className="w-full text-[13px] text-fg-muted">
                  Results based on fewer than {minRecords} job posts are marked “Limited data”.
                </p>
              )}
            </Card>

            <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
              <Card>
                <SectionTitle title="Job posts by role" />
                <PlotlyChart data={roleChart} layout={layouts.role} style={{ width: '100%', height: '320px' }} />
              </Card>
              <Card>
                <SectionTitle title="Most requested skills" />
                <PlotlyChart data={skillChart} layout={layouts.skill} style={{ width: '100%', height: '320px' }} />
              </Card>
            </div>

            <Card>
              <SectionTitle
                title="Demand over time"
                description="How the number of job posts has changed. 100 is the level at the start of the period."
                action={
                  <SelectField label="Role" hideLabel value={trendRole} onChange={(e) => setTrendRole(e.target.value)} className="min-w-52">
                    <option value="all">All roles</option>
                    {roles.map((r) => (
                      <option key={r.role_id} value={r.role_id}>
                        {r.title}
                      </option>
                    ))}
                  </SelectField>
                }
              />
              {trendChart.length ? (
                <PlotlyChart data={trendChart} layout={layouts.trend} style={{ width: '100%', height: '340px' }} />
              ) : (
                <p className="py-10 text-center text-sm text-fg-muted">There isn’t enough dated data to show a trend for this role.</p>
              )}
            </Card>

            {rolesDemand.length >= 2 && roleA && roleB && (
              <Card>
                <SectionTitle title="Compare two roles" />
                <div className="mb-4 grid grid-cols-1 gap-3 sm:grid-cols-2">
                  <SelectField label="First role" value={roleA.role_id} onChange={(e) => setCompareA(e.target.value)}>
                    {rolesDemand.map((r) => (
                      <option key={r.role_id} value={r.role_id}>
                        {r.role_title}
                      </option>
                    ))}
                  </SelectField>
                  <SelectField label="Second role" value={roleB.role_id} onChange={(e) => setCompareB(e.target.value)}>
                    {rolesDemand.map((r) => (
                      <option key={r.role_id} value={r.role_id}>
                        {r.role_title}
                      </option>
                    ))}
                  </SelectField>
                </div>
                <div className="grid grid-cols-1 gap-4 md:grid-cols-[minmax(0,1fr)_minmax(0,2fr)]">
                  <dl className="grid grid-cols-1 content-start gap-4">
                    {[roleA, roleB].map((r) => (
                      <div key={r.role_id} className="rounded-xl border border-line p-4">
                        <dt className="text-sm font-semibold">{r.role_title}</dt>
                        <dd className="mt-1 text-sm text-fg-muted">
                          {r.openings.toLocaleString()} job posts · {r.growth_rate > 0 ? '+' : ''}
                          {r.growth_rate}% growth
                        </dd>
                      </div>
                    ))}
                  </dl>
                  <PlotlyChart data={compareChart} layout={layouts.compare} style={{ width: '100%', height: '280px' }} />
                </div>
              </Card>
            )}

            {locations.length > 0 && (
              <Card>
                <SectionTitle title="By location" />
                <ul className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
                  {locations.map((loc) => {
                    const limited = loc.sample_size < minRecords;
                    return (
                      <li key={loc.location} className="rounded-xl border border-line p-4">
                        <div className="flex items-center justify-between gap-2">
                          <p className="flex items-center gap-1.5 text-sm font-semibold">
                            <MapPin size={14} aria-hidden="true" />
                            {loc.location}
                          </p>
                          {limited && <Badge tone="warning">Limited data</Badge>}
                        </div>
                        <p className="mt-2 text-2xl font-medium tracking-tight">{loc.total_openings.toLocaleString()}</p>
                        <p className="text-[13px] text-fg-muted">job posts · based on {loc.sample_size.toLocaleString()} posts</p>
                        <p className="mt-3 text-[13px]">
                          <span className="font-medium">Top roles:</span> <span className="text-fg-muted">{loc.top_roles.join(', ')}</span>
                        </p>
                        <p className="mt-1 text-[13px]">
                          <span className="font-medium">Top skills:</span> <span className="text-fg-muted">{loc.top_skills.join(', ')}</span>
                        </p>
                      </li>
                    );
                  })}
                </ul>
              </Card>
            )}
          </>
        )
      )}

      <StepFooter
        text="That’s the whole journey. Check your progress and come back to update your skills as you learn."
        actionLabel="Back to my journey"
        target="dashboard"
        onNavigate={onNavigate}
      />

      <DisclaimerBanner type="market" />
    </div>
  );
};

export default MarketAnalyticsPage;
