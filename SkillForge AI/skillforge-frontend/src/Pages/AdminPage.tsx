import React, { useEffect, useMemo, useState } from 'react';
import { AlertTriangle, CheckCircle2, Search } from 'lucide-react';
import PlotlyChart from '../Charts/PlotlyChart';
import ErrorAlert from '../Components/Common/ErrorAlert';
import LoadingSpinner from '../Components/Common/LoadingSpinner';
import { Badge, Button, Card, CountUp, PageHeader, SectionTitle } from '../Components/UI/primitives';
import { useProfile } from '../context/ProfileContext';
import * as api from '../API_Client/skillforgeApi';
import type { AdminAccountList, AdminOverview } from '../API_Client/types';
import { useChartColors } from '../utils/chartTheme';
import { formatPostDate } from '../utils/gaps';
import { cx, inputClass } from '../utils/ui';

const PAGE_SIZE = 25;

/** "1 member", "3 members". */
const count = (n: number, one: string, many = `${one}s`) => `${n} ${n === 1 ? one : many}`;

/** One number with its label and a small line under it. */
const Stat: React.FC<{ label: string; value: number | null; suffix?: string; note?: string }> = ({ label, value, suffix = '', note }) => (
  <div className="flex flex-col gap-1.5 border-t border-line pt-3">
    <span className="text-[13px] text-fg-muted">{label}</span>
    {value === null ? (
      <span className="text-2xl text-fg-subtle">Not yet</span>
    ) : (
      <CountUp className="text-3xl font-medium tracking-tight tabular-nums" value={value} suffix={suffix} />
    )}
    {note && <span className="text-[12px] text-fg-subtle">{note}</span>}
  </div>
);

/** Ranked list with a thin bar per row (top careers, most missing skills). */
const RankedList: React.FC<{ rows: Array<{ label: string; count: number }>; empty: string }> = ({ rows, empty }) => {
  const max = Math.max(1, ...rows.map((r) => r.count));
  if (rows.length === 0) return <p className="text-sm text-fg-muted">{empty}</p>;
  return (
    <ol className="flex flex-col gap-2.5">
      {rows.map((r, i) => (
        <li key={r.label} className="grid grid-cols-[1.5rem_minmax(0,1fr)_2.5rem] items-center gap-3 text-sm">
          <span className="tabular-nums text-fg-subtle">{i + 1}</span>
          <div className="min-w-0">
            <p className="truncate">{r.label}</p>
            <span className="mt-1 block h-1.5 rounded-full bg-subtle" aria-hidden="true">
              <span className="block h-full rounded-full bg-accent" style={{ width: `${(r.count / max) * 100}%` }} />
            </span>
          </div>
          <span className="text-right font-semibold tabular-nums">{r.count}</span>
        </li>
      ))}
    </ol>
  );
};

/**
 * Admin dashboard (Phase F6): who uses SkillForge, what they do with it, and checks on the data.
 * The sidebar shows the link only to admins; the server answers 404 to everyone else.
 */
export const AdminPage: React.FC = () => {
  const { account, mockMode } = useProfile();
  const colors = useChartColors();
  const [overview, setOverview] = useState<AdminOverview | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [retry, setRetry] = useState(0);
  const [query, setQuery] = useState('');
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const [accounts, setAccounts] = useState<AdminAccountList | null>(null);

  useEffect(() => {
    let live = true;
    api.getAdminOverview()
      .then((o) => live && (setOverview(o), setError(null)))
      .catch((err) => live && setError(err instanceof Error && err.message ? err.message : 'The dashboard could not load.'));
    return () => {
      live = false;
    };
  }, [retry]);

  useEffect(() => {
    const t = window.setTimeout(() => {
      setSearch(query.trim());
      setPage(1);
    }, 300);
    return () => window.clearTimeout(t);
  }, [query]);

  useEffect(() => {
    let live = true;
    api.getAdminAccounts(search, page, PAGE_SIZE).then((a) => live && setAccounts(a)).catch(() => live && setAccounts(null));
    return () => {
      live = false;
    };
  }, [search, page, retry]);

  const chart = useMemo(() => {
    if (!overview) return null;
    const days = overview.daily.map((d) => d.day);
    return {
      data: [
        { type: 'bar', name: 'Sign-ups', x: days, y: overview.daily.map((d) => d.signups), marker: { color: colors[0] } },
        { type: 'bar', name: 'Resumes analysed', x: days, y: overview.daily.map((d) => d.resumes), marker: { color: colors[1] } },
      ],
      layout: {
        barmode: 'group',
        margin: { l: 30, r: 10, t: 10, b: 40 },
        legend: { orientation: 'h', y: -0.25 },
        yaxis: { rangemode: 'tozero', dtick: 1 },
        xaxis: { type: 'date', tickformat: '%d %b' },
      },
    };
  }, [overview, colors]);

  if (!account?.is_admin && !mockMode) {
    // Only reachable by typing #admin: say what it is without showing anything.
    return (
      <Card>
        <p className="text-sm text-fg-muted">This page is for SkillForge admins only.</p>
      </Card>
    );
  }
  if (error) return <ErrorAlert title="The dashboard didn’t load" message={error} onRetry={() => setRetry((n) => n + 1)} />;
  if (!overview || !chart) return <LoadingSpinner message="Loading the dashboard…" />;

  const o = overview;
  const reports = o.activity.skill_gap_reports;
  const failing = o.checks.filter((c) => !c.ok).length;

  return (
    <div className="flex flex-col gap-8">
      <PageHeader
        title="Admin dashboard"
        description="Who uses SkillForge, what they do with it, and checks on the data behind it."
        actions={mockMode ? <Badge tone="outline">Example numbers</Badge> : undefined}
      />

      <section aria-label="Key numbers" className="grid grid-cols-2 gap-x-6 gap-y-6 md:grid-cols-3 xl:grid-cols-6">
        <Stat label="Accounts" value={o.accounts.total} note={`${count(o.accounts.members, 'member')}, ${count(o.accounts.guests, 'guest')}`} />
        <Stat label="New in 7 days" value={o.accounts.new_last_7_days} note={`${o.accounts.active_last_7_days} active in 7 days`} />
        <Stat label="Resumes analysed" value={o.resumes.analysed} note={o.resumes.failed ? `${o.resumes.failed} could not be read` : 'None failed'} />
        <Stat label="Average resume score" value={o.resumes.average_score === null ? null : Math.round(o.resumes.average_score)} suffix=" / 100"
          note={`${o.resumes.score_bands.strong} strong, ${o.resumes.score_bands.good} good, ${o.resumes.score_bands.needs_work} need work`} />
        <Stat label="Skill-gap reports" value={reports.career + reports.job_board + reports.pasted}
          note={`${reports.career} career, ${reports.job_board} job board, ${reports.pasted} pasted`} />
        <Stat label="Learning plans" value={o.activity.learning_plans} note={count(o.activity.career_match_runs, 'career match run')} />
      </section>

      <Card>
        <SectionTitle title="Last 30 days" description="Sign-ups and resumes analysed per day." />
        <PlotlyChart data={chart.data} layout={chart.layout} style={{ width: '100%', height: '260px' }} chartId="admin-daily" />
        <p className="sr-only">
          {o.daily.filter((d) => d.signups || d.resumes).map((d) => `${d.day}: ${d.signups} sign-ups, ${d.resumes} resumes.`).join(' ')}
        </p>
      </Card>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Card>
          <SectionTitle title="Careers people aim for" description="Career goals saved on profiles." />
          <RankedList rows={o.top_careers.map((c) => ({ label: c.title, count: c.count }))} empty="No career goals saved yet." />
        </Card>
        <Card>
          <SectionTitle title="Skills people are missing most" description="Across all skill-gap reports." />
          <RankedList rows={o.top_missing_skills.map((s) => ({ label: s.skill, count: s.count }))} empty="No skill-gap reports yet." />
        </Card>
      </div>

      <Card>
        <SectionTitle
          title="Data checks"
          description={failing ? `${failing} ${failing === 1 ? 'check needs' : 'checks need'} a look.` : 'Everything looks fine.'}
        />
        <ul className="divide-y divide-line">
          {o.checks.map((c) => (
            <li key={c.key} className="flex items-start gap-3 py-3">
              {c.ok ? (
                <CheckCircle2 size={18} className="mt-0.5 shrink-0 text-success" aria-label="OK" />
              ) : (
                <AlertTriangle size={18} className="mt-0.5 shrink-0 text-warning" aria-label="Needs a look" />
              )}
              <div className="min-w-0">
                <p className="text-sm font-semibold">{c.label}</p>
                <p className="text-[13px] text-fg-muted">{c.detail}</p>
              </div>
            </li>
          ))}
        </ul>
        <p className="mt-3 border-t border-line pt-3 text-[13px] text-fg-muted">
          {o.data.skills} skills, {o.data.careers} careers, {o.data.learning_resources} learning resources, {o.data.job_posts.toLocaleString()} job posts
          {o.data.job_sources.length > 0 && ` from ${o.data.job_sources.map((s) => (s.name.toLowerCase().includes(s.type) ? s.name : `${s.name} (${s.type})`)).join(', ')}`}.
        </p>
      </Card>

      <Card>
        <SectionTitle title="Accounts" description={accounts ? `${accounts.total.toLocaleString()} accounts, newest first.` : undefined} />
        <div className="relative mb-4 max-w-sm">
          <Search size={16} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-fg-subtle" aria-hidden="true" />
          <label htmlFor="admin-search" className="sr-only">Search accounts</label>
          <input id="admin-search" type="search" className={cx(inputClass, 'pl-9')} placeholder="Name or email" value={query}
            onChange={(e) => setQuery(e.target.value)} maxLength={100} />
        </div>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[720px] text-left text-sm">
            <thead className="border-b border-line text-[12px] text-fg-subtle">
              <tr>
                <th className="py-2 pr-3 font-medium">Account</th>
                <th className="py-2 pr-3 font-medium">Joined</th>
                <th className="py-2 pr-3 font-medium">Last active</th>
                <th className="py-2 pr-3 font-medium">Career goal</th>
                <th className="py-2 pr-3 text-right font-medium">Skills</th>
                <th className="py-2 text-right font-medium">Resume score</th>
              </tr>
            </thead>
            <tbody>
              {(accounts?.items ?? []).map((a) => (
                <tr key={a.account_id} className="border-b border-line last:border-b-0">
                  <td className="py-2.5 pr-3">
                    <div className="flex items-center gap-2">
                      <span className="font-medium">{a.name || 'No name'}</span>
                      {a.is_guest && <Badge tone="outline">Guest</Badge>}
                      {a.is_admin && <Badge tone="solid">Admin</Badge>}
                    </div>
                    {a.email && <span className="text-[12px] text-fg-muted">{a.email}</span>}
                  </td>
                  <td className="py-2.5 pr-3 text-fg-muted">{formatPostDate(a.created_at.slice(0, 10))}</td>
                  <td className="py-2.5 pr-3 text-fg-muted">{a.last_active ? formatPostDate(a.last_active.slice(0, 10)) : 'Not yet'}</td>
                  <td className="py-2.5 pr-3">{a.career_goal || <span className="text-fg-subtle">Not set</span>}</td>
                  <td className="py-2.5 pr-3 text-right tabular-nums">{a.skills}</td>
                  <td className="py-2.5 text-right tabular-nums">{a.latest_score ?? <span className="text-fg-subtle">Not yet</span>}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {accounts && accounts.total > PAGE_SIZE && (
          <div className="mt-4 flex items-center justify-between gap-3 text-sm">
            <span className="text-fg-muted">
              Page {page} of {Math.ceil(accounts.total / PAGE_SIZE)}
            </span>
            <div className="flex gap-2">
              <Button size="sm" variant="secondary" disabled={page === 1} onClick={() => setPage((p) => p - 1)}>Previous</Button>
              <Button size="sm" variant="secondary" disabled={page * PAGE_SIZE >= accounts.total} onClick={() => setPage((p) => p + 1)}>Next</Button>
            </div>
          </div>
        )}
      </Card>
    </div>
  );
};

export default AdminPage;
