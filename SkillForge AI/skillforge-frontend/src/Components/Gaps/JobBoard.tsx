import React, { useEffect, useRef, useState } from 'react';
import { ArrowUpRight, Banknote, Briefcase, Check, Clock, MapPin, Search } from 'lucide-react';
import type { CareerRole, JobPost, JobPostList, JobPostSort } from '../../API_Client/types';
import * as api from '../../API_Client/skillforgeApi';
import ErrorAlert from '../Common/ErrorAlert';
import EmptyState from '../Common/EmptyState';
import { Button, SelectField } from '../UI/primitives';
import { cx, inputClass } from '../../utils/ui';
import { staggerStyle } from '../../utils/motion';
import { companyInitials, experienceLabel, formatPostDate, logoTone, postedAgo, salaryLabel } from '../../utils/gaps';

interface JobBoardProps {
  profileId: string;
  roles: CareerRole[];
  /** Changes when the user's skills change, so the "you have" counts are fetched again. */
  skillsKey: string;
  onOpen: (post: JobPost) => void;
}

const PAGE_SIZE = 12;
const CHIPS_SHOWN = 6;

/** How much of a post's skill list the user has, as a small bar and words (`inline`: one row, for the card footer). */
export const HaveMeter: React.FC<{ have: number; total: number; inline?: boolean }> = ({ have, total, inline = false }) => (
  <div className={inline ? 'flex items-center gap-2.5' : 'flex min-w-36 flex-col items-end gap-1.5'}>
    <span className="flex h-1.5 w-24 overflow-hidden rounded-full bg-subtle" aria-hidden="true">
      <span className="h-full rounded-full bg-accent" style={{ width: `${total ? (have / total) * 100 : 0}%` }} />
    </span>
    <span className="text-[13px] text-fg-muted">
      {total ? (
        <>
          You have <span className="font-semibold text-fg">{have} of {total}</span> skills
        </>
      ) : (
        'No skills listed'
      )}
    </span>
  </div>
);

/** Square logo tile with the company's initials (the sample companies are made up and have no logos). */
export const CompanyLogo: React.FC<{ name: string; size?: 'md' | 'lg' }> = ({ name, size = 'md' }) => (
  <span
    aria-hidden="true"
    className={cx(
      'flex shrink-0 items-center justify-center rounded-xl font-semibold tracking-tight',
      size === 'lg' ? 'h-14 w-14 text-lg' : 'h-11 w-11 text-sm',
      logoTone(name)
    )}
  >
    {companyInitials(name)}
  </span>
);

export const JobTag: React.FC<{ icon: React.ElementType; children: React.ReactNode }> = ({ icon: Icon, children }) => (
  <li className="inline-flex items-center gap-1 rounded-md border border-line px-2 py-0.5 text-fg-muted">
    <Icon size={12} aria-hidden="true" />
    {children}
  </li>
);

/**
 * The job board on the Skill gaps page (plan Phase F2): sample job posts like a job site, with search, career and
 * city filters, "best match first" sorting, and per post which of its skills the user already has.
 * Kept mounted (hidden) while a report is open, so filters and loaded pages survive "Back to job posts".
 */
export const JobBoard: React.FC<JobBoardProps> = ({ profileId, roles, skillsKey, onOpen }) => {
  const [query, setQuery] = useState('');
  const [search, setSearch] = useState(''); // the query after a short pause in typing
  const [roleId, setRoleId] = useState('');
  const [city, setCity] = useState('');
  const [sort, setSort] = useState<JobPostSort>('match');
  const [data, setData] = useState<JobPostList | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [retry, setRetry] = useState(0);
  const [loadingMore, setLoadingMore] = useState(false);
  // The filters the shown list belongs to: while they differ from the current ones, page 1 is loading.
  const key = [profileId, search, roleId, city, sort, skillsKey, retry].join('|');
  const [loadedKey, setLoadedKey] = useState('');
  const loading = loadedKey !== key || loadingMore;
  const requestRef = useRef(0);

  useEffect(() => {
    const t = window.setTimeout(() => setSearch(query.trim()), 300);
    return () => window.clearTimeout(t);
  }, [query]);

  const fetchPage = (page: number) =>
    api.getJobPosts(profileId, { q: search, role_id: roleId, city, sort, page, page_size: PAGE_SIZE });
  const problem = (err: unknown) => (err instanceof Error && err.message ? err.message : 'We couldn’t load the job posts.');

  // Page 1 whenever the filters (or the user's skills) change; only the newest request is shown.
  useEffect(() => {
    const request = ++requestRef.current;
    fetchPage(1)
      .then((res) => {
        if (request !== requestRef.current) return;
        setData(res);
        setError(null);
      })
      .catch((err) => {
        if (request === requestRef.current) setError(problem(err));
      })
      .finally(() => {
        if (request === requestRef.current) setLoadedKey(key);
      });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);

  const loadMore = async () => {
    if (!data) return;
    const request = ++requestRef.current;
    setLoadingMore(true);
    try {
      const res = await fetchPage(data.page + 1);
      if (request === requestRef.current) setData((prev) => (prev ? { ...res, items: [...prev.items, ...res.items] } : res));
    } catch (err) {
      if (request === requestRef.current) setError(problem(err));
    } finally {
      setLoadingMore(false);
    }
  };

  const filtered = !!(search || roleId || city);
  const clear = () => {
    setQuery('');
    setSearch('');
    setRoleId('');
    setCity('');
  };

  return (
    <section aria-label="Job posts" className="flex flex-col gap-4">
      <div className="grid grid-cols-2 gap-3 rounded-2xl border border-line bg-surface p-4 lg:grid-cols-[minmax(0,2fr)_repeat(3,minmax(0,1fr))]">
        <div className="col-span-2 flex flex-col gap-1.5 lg:col-span-1">
          <label htmlFor="job-search" className="text-sm font-medium">Search</label>
          <div className="relative">
            <Search size={16} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-fg-subtle" aria-hidden="true" />
            <input
              id="job-search"
              type="search"
              className={cx(inputClass, 'pl-9')}
              placeholder="Job title, company or skill"
              value={query}
              maxLength={100}
              onChange={(e) => setQuery(e.target.value)}
            />
          </div>
        </div>
        <SelectField label="Career" value={roleId} onChange={(e) => setRoleId(e.target.value)}>
          <option value="">All careers</option>
          {roles.map((r) => (
            <option key={r.role_id} value={r.role_id}>{r.title}</option>
          ))}
        </SelectField>
        <SelectField label="City" value={city} onChange={(e) => setCity(e.target.value)}>
          <option value="">All cities</option>
          {(data?.cities ?? []).map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </SelectField>
        <SelectField label="Sort" className="col-span-2 lg:col-span-1" value={sort} onChange={(e) => setSort(e.target.value as JobPostSort)}>
          <option value="match">Best match first</option>
          <option value="newest">Newest first</option>
        </SelectField>
      </div>

      {data && (
        <div className="flex flex-wrap items-baseline justify-between gap-2 text-[13px] text-fg-muted" aria-live="polite">
          <p>
            <span className="font-semibold text-fg">{data.total.toLocaleString()}</span> {data.sample_data ? 'sample job posts' : 'job posts'}
            {filtered ? ' match' : ''}
            {filtered && (
              <button type="button" onClick={clear} className="ml-2 font-semibold text-fg underline-offset-2 hover:underline">
                Clear filters
              </button>
            )}
          </p>
          {data.sample_data && <p>Written for testing SkillForge: made-up companies, not real adverts.</p>}
        </div>
      )}

      {error && <ErrorAlert title="Job posts didn’t load" message={error} onRetry={() => setRetry((n) => n + 1)} />}

      {data && data.items.length === 0 && !loading && (
        <EmptyState
          icon={<Search size={20} aria-hidden="true" />}
          title="No job posts match"
          description="Try another word, or show every career and city."
          actionText={filtered ? 'Clear filters' : undefined}
          onAction={filtered ? clear : undefined}
        />
      )}

      {data && data.items.length > 0 && (
        <ul className={cx('sf-stagger flex flex-col gap-3 transition-opacity', loading && 'opacity-60')} key={`${search}|${roleId}|${city}|${sort}`}>
          {data.items.map((p, i) => {
            // skills still missing first, so "+N more" never hides the gaps
            const shown = [...p.skills].sort((a, b) => Number(a.have) - Number(b.have)).slice(0, CHIPS_SHOWN);
            return (
              <li key={p.posting_id} style={staggerStyle(Math.min(i, 11))}>
                {/* The whole card is clickable through the button's stretched ::after (valid HTML: no lists in a button). */}
                {/* Phase F5: laid out like a listing on a job site; the whole card opens the job (stretched button). */}
                <article className="group relative flex gap-4 rounded-2xl border border-line bg-surface p-4 transition-[border-color,box-shadow] hover:border-line-strong hover:shadow-[0_6px_20px_-12px_rgb(0_0_0/0.25)] sm:p-5">
                  <CompanyLogo name={p.company} />
                  <div className="flex min-w-0 flex-1 flex-col gap-3">
                    <div className="flex items-start justify-between gap-3">
                      <div className="min-w-0">
                        <h3 className="text-base font-semibold leading-snug group-hover:underline group-hover:underline-offset-2">{p.title}</h3>
                        <p className="mt-0.5 text-sm text-fg-muted">
                          {p.company} <span aria-hidden="true">·</span> {p.location}
                        </p>
                      </div>
                      <span className="shrink-0 whitespace-nowrap text-[12px] text-fg-subtle" title={`Posted ${formatPostDate(p.posted_at)}`}>
                        {postedAgo(p.posted_at)}
                      </span>
                    </div>
                    <ul className="flex flex-wrap gap-1.5 text-[12px]" aria-label="About this job">
                      {p.work_setup && <JobTag icon={MapPin}>{p.work_setup}</JobTag>}
                      <JobTag icon={Briefcase}>{p.job_type ?? 'Full-time'}</JobTag>
                      <JobTag icon={Clock}>{experienceLabel(p.experience)}</JobTag>
                      {salaryLabel(p.salary_min, p.salary_max, p.job_type) && (
                        <JobTag icon={Banknote}>{salaryLabel(p.salary_min, p.salary_max, p.job_type)}</JobTag>
                      )}
                    </ul>
                    {shown.length > 0 && (
                      <ul className="flex flex-wrap gap-1.5" aria-label="Skills in this post">
                        {shown.map((s) => (
                          <li
                            key={s.skill_id}
                            className={cx(
                              'inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-xs font-medium',
                              s.have ? 'bg-success-soft text-success' : 'bg-subtle text-fg-muted'
                            )}
                          >
                            {s.have && <Check size={12} aria-hidden="true" />}
                            {s.name}
                            <span className="sr-only">{s.have ? ' (you have it)' : ' (you don’t have it yet)'}</span>
                          </li>
                        ))}
                        {p.skills.length > shown.length && (
                          <li className="px-1 py-0.5 text-xs text-fg-subtle">+{p.skills.length - shown.length} more</li>
                        )}
                      </ul>
                    )}
                    <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-2 border-t border-line pt-3">
                      <HaveMeter have={p.have_count} total={p.skill_count} inline />
                      <div className="flex items-center gap-3">
                        {p.sample_data && <span className="text-[12px] text-fg-subtle">Sample post</span>}
                        <button
                          type="button"
                          onClick={() => onOpen(p)}
                          aria-label={`View ${p.title} at ${p.company} and check my skills`}
                          className="inline-flex items-center gap-1 rounded-md text-sm font-semibold text-accent-text underline-offset-2 after:absolute after:inset-0 after:rounded-2xl hover:underline"
                        >
                          View job
                          <ArrowUpRight size={15} aria-hidden="true" />
                        </button>
                      </div>
                    </div>
                  </div>
                </article>
              </li>
            );
          })}
        </ul>
      )}

      {data && data.items.length < data.total && (
        <Button variant="secondary" className="self-center" disabled={loading} onClick={() => void loadMore()}>
          {loading ? 'Loading…' : `Show more (${(data.total - data.items.length).toLocaleString()} left)`}
        </Button>
      )}
      {!data && loading && <p className="py-8 text-center text-sm text-fg-muted" role="status">Loading job posts…</p>}
    </section>
  );
};

export default JobBoard;
