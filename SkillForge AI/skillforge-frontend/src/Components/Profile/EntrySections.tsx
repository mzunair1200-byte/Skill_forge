import React, { useState } from 'react';
import { Pencil, Plus, Trash2 } from 'lucide-react';
import { useProfile } from '../../context/ProfileContext';
import type { EntryInput, ProfileEducation, ProfileExperience, ProfileProject } from '../../API_Client/types';
import ErrorAlert from '../Common/ErrorAlert';
import { Badge, Button, Card, SectionTitle, SelectField } from '../UI/primitives';
import { cx, inputClass } from '../../utils/ui';
import { dateRange, joinParts } from '../../utils/labels';

/**
 * Experience, education and projects on the Skills page (Phase F4c, SRDS FR-03/04): filled from the resume, and the
 * user can add, edit or remove entries. Anything added or edited is the user's own, so a new resume never replaces it.
 */

const EXPERIENCE_TYPE: Record<ProfileExperience['type'], string> = {
  job: 'Job',
  internship: 'Internship',
  freelance: 'Freelance',
  research: 'Research',
};

const problem = (err: unknown) => (err instanceof Error && err.message ? err.message : 'That didn’t save. Please try again.');

const Field: React.FC<{ id: string; label: string; hint?: string; children: React.ReactNode; className?: string }> = ({
  id,
  label,
  hint,
  children,
  className,
}) => (
  <div className={cx('flex flex-col gap-1.5', className)}>
    <label htmlFor={id} className="text-sm font-medium">
      {label} {hint && <span className="font-normal text-fg-subtle">{hint}</span>}
    </label>
    {children}
  </div>
);

/** Save / Cancel row shared by the three forms. */
const FormButtons: React.FC<{ saving: boolean; onCancel: () => void }> = ({ saving, onCancel }) => (
  <div className="flex flex-wrap gap-2">
    <Button type="submit" size="sm" disabled={saving}>{saving ? 'Saving…' : 'Save'}</Button>
    <Button type="button" size="sm" variant="ghost" onClick={onCancel} disabled={saving}>Cancel</Button>
  </div>
);

/** Edit and Remove buttons for one entry; Remove asks once to confirm. */
const RowActions: React.FC<{ label: string; onEdit: () => void; onRemove: () => Promise<void> }> = ({ label, onEdit, onRemove }) => {
  const [confirming, setConfirming] = useState(false);
  const [busy, setBusy] = useState(false);
  if (confirming) {
    return (
      <div className="flex flex-wrap items-center gap-2 text-[13px]">
        <span>Remove this?</span>
        <Button
          size="sm"
          variant="danger"
          disabled={busy}
          onClick={async () => {
            setBusy(true);
            try {
              await onRemove();
            } finally {
              setBusy(false);
              setConfirming(false);
            }
          }}
        >
          {busy ? 'Removing…' : 'Yes, remove'}
        </Button>
        <Button size="sm" variant="ghost" onClick={() => setConfirming(false)} disabled={busy}>Cancel</Button>
      </div>
    );
  }
  return (
    <div className="flex shrink-0 gap-1">
      <button type="button" onClick={onEdit} aria-label={`Edit ${label}`} title="Edit"
        className="flex h-8 w-8 items-center justify-center rounded-full text-fg-muted hover:bg-subtle hover:text-fg">
        <Pencil size={15} aria-hidden="true" />
      </button>
      <button type="button" onClick={() => setConfirming(true)} aria-label={`Remove ${label}`} title="Remove"
        className="flex h-8 w-8 items-center justify-center rounded-full text-fg-muted hover:bg-subtle hover:text-danger">
        <Trash2 size={15} aria-hidden="true" />
      </button>
    </div>
  );
};

const SourceNote: React.FC<{ source?: 'resume' | 'user' }> = ({ source }) => (
  <span className="text-[12px] text-fg-subtle">{source === 'user' ? 'Added or edited by you' : 'From your resume'}</span>
);

// ---------- Experience ----------

const EMPTY_EXPERIENCE: EntryInput<'experience'> = { title: '', organization: '', type: 'job', start_date: '', end_date: null, description: '' };

const ExperienceForm: React.FC<{ initial: EntryInput<'experience'>; onSave: (d: EntryInput<'experience'>) => Promise<void>; onCancel: () => void }> = ({
  initial,
  onSave,
  onCancel,
}) => {
  const [d, setD] = useState(initial);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const set = (patch: Partial<EntryInput<'experience'>>) => setD((x) => ({ ...x, ...patch }));
  return (
    <form
      className="flex flex-col gap-3 rounded-xl border border-line bg-soft p-4"
      onSubmit={async (e) => {
        e.preventDefault();
        if (!d.title.trim()) return setError('Please add a job title.');
        setSaving(true);
        setError(null);
        try {
          await onSave({ ...d, end_date: d.end_date?.trim() || null });
        } catch (err) {
          setError(problem(err));
          setSaving(false);
        }
      }}
    >
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <Field id="exp-title" label="Job title"><input id="exp-title" className={inputClass} value={d.title} maxLength={200} onChange={(e) => set({ title: e.target.value })} placeholder="e.g. Web Developer Intern" /></Field>
        <Field id="exp-org" label="Company or organisation"><input id="exp-org" className={inputClass} value={d.organization} maxLength={200} onChange={(e) => set({ organization: e.target.value })} /></Field>
        <SelectField label="Type" id="exp-type" value={d.type} onChange={(e) => set({ type: e.target.value as ProfileExperience['type'] })}>
          {Object.entries(EXPERIENCE_TYPE).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </SelectField>
        <div className="grid grid-cols-2 gap-3">
          <Field id="exp-start" label="From"><input id="exp-start" className={inputClass} value={d.start_date} maxLength={20} onChange={(e) => set({ start_date: e.target.value })} placeholder="Jun 2025" /></Field>
          <Field id="exp-end" label="To" hint="(empty = now)"><input id="exp-end" className={inputClass} value={d.end_date ?? ''} maxLength={20} onChange={(e) => set({ end_date: e.target.value })} placeholder="Aug 2025" /></Field>
        </div>
      </div>
      <Field id="exp-desc" label="What you did" hint="(optional, one point per line)">
        <textarea id="exp-desc" className={cx(inputClass, '!h-auto min-h-24 resize-y py-2.5')} value={d.description} maxLength={3000} onChange={(e) => set({ description: e.target.value })} />
      </Field>
      {error && <ErrorAlert message={error} />}
      <FormButtons saving={saving} onCancel={onCancel} />
    </form>
  );
};

export const ExperienceSection: React.FC = () => {
  const { experience, addEntry, editEntry, removeEntry } = useProfile();
  const [editing, setEditing] = useState<string | null>(null); // entry id, 'new' or null
  const [removeError, setRemoveError] = useState<string | null>(null);
  return (
    <Card>
      <SectionTitle
        title="Experience"
        description="From your resume. Add or correct anything we missed."
        action={editing !== 'new' && <Button size="sm" variant="secondary" onClick={() => setEditing('new')}><Plus size={15} aria-hidden="true" /> Add</Button>}
      />
      {editing === 'new' && (
        <div className="mb-4">
          <ExperienceForm initial={EMPTY_EXPERIENCE} onCancel={() => setEditing(null)} onSave={async (d) => { await addEntry('experience', d); setEditing(null); }} />
        </div>
      )}
      {experience.length === 0 && editing !== 'new' ? (
        <p className="text-sm text-fg-muted">No experience yet. Internships, freelance work and part-time jobs all count.</p>
      ) : (
        <ul className="flex flex-col gap-4">
          {experience.map((x: ProfileExperience) =>
            editing === x.experience_id ? (
              <li key={x.experience_id}>
                <ExperienceForm
                  initial={{ title: x.title, organization: x.organization, type: x.type, start_date: x.start_date, end_date: x.end_date ?? null, description: x.description }}
                  onCancel={() => setEditing(null)}
                  onSave={async (d) => { await editEntry('experience', x.experience_id, d); setEditing(null); }}
                />
              </li>
            ) : (
              <li key={x.experience_id} className="flex items-start gap-3">
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <p className="text-sm font-semibold">{x.title}</p>
                    <Badge>{EXPERIENCE_TYPE[x.type] ?? x.type}</Badge>
                  </div>
                  <p className="text-[13px] text-fg-muted">{joinParts(x.organization, dateRange(x.start_date, x.end_date))}</p>
                  {/* one bullet per line, as on the resume */}
                  {x.description && <p className="mt-1 whitespace-pre-line text-sm text-fg-muted">{x.description}</p>}
                  <SourceNote source={x.source} />
                </div>
                <RowActions
                  label={x.title}
                  onEdit={() => setEditing(x.experience_id)}
                  onRemove={async () => {
                    setRemoveError(null);
                    try { await removeEntry('experience', x.experience_id); } catch (err) { setRemoveError(problem(err)); }
                  }}
                />
              </li>
            )
          )}
        </ul>
      )}
      {removeError && <ErrorAlert className="mt-3" message={removeError} />}
    </Card>
  );
};

// ---------- Education ----------

const EMPTY_EDUCATION: EntryInput<'education'> = { institution: '', degree: '', field: '', start_year: null, end_year: null };
const toYear = (v: string) => (v.trim() ? Number(v) : null);

const EducationForm: React.FC<{ initial: EntryInput<'education'>; onSave: (d: EntryInput<'education'>) => Promise<void>; onCancel: () => void }> = ({
  initial,
  onSave,
  onCancel,
}) => {
  const [d, setD] = useState(initial);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const set = (patch: Partial<EntryInput<'education'>>) => setD((x) => ({ ...x, ...patch }));
  return (
    <form
      className="flex flex-col gap-3 rounded-xl border border-line bg-soft p-4"
      onSubmit={async (e) => {
        e.preventDefault();
        if (!d.institution.trim()) return setError('Please add the university, college or school.');
        if (d.start_year && d.end_year && d.end_year < d.start_year) return setError('The end year can’t be before the start year.');
        setSaving(true);
        setError(null);
        try {
          await onSave(d);
        } catch (err) {
          setError(problem(err));
          setSaving(false);
        }
      }}
    >
      <Field id="edu-inst" label="University, college or school">
        <input id="edu-inst" className={inputClass} value={d.institution} maxLength={200} onChange={(e) => set({ institution: e.target.value })} placeholder="e.g. COMSATS University Islamabad" />
      </Field>
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <Field id="edu-degree" label="Degree"><input id="edu-degree" className={inputClass} value={d.degree} maxLength={200} onChange={(e) => set({ degree: e.target.value })} placeholder="BS, Intermediate, Diploma…" /></Field>
        <Field id="edu-field" label="Subject"><input id="edu-field" className={inputClass} value={d.field} maxLength={200} onChange={(e) => set({ field: e.target.value })} placeholder="Computer Science" /></Field>
        <Field id="edu-start" label="Start year"><input id="edu-start" type="number" min={1950} max={2100} className={inputClass} value={d.start_year ?? ''} onChange={(e) => set({ start_year: toYear(e.target.value) })} /></Field>
        <Field id="edu-end" label="End year" hint="(empty = still studying)"><input id="edu-end" type="number" min={1950} max={2100} className={inputClass} value={d.end_year ?? ''} onChange={(e) => set({ end_year: toYear(e.target.value) })} /></Field>
      </div>
      {error && <ErrorAlert message={error} />}
      <FormButtons saving={saving} onCancel={onCancel} />
    </form>
  );
};

export const EducationSection: React.FC = () => {
  const { education, addEntry, editEntry, removeEntry } = useProfile();
  const [editing, setEditing] = useState<string | null>(null);
  const [removeError, setRemoveError] = useState<string | null>(null);
  return (
    <Card>
      <SectionTitle
        title="Education"
        description="From your resume. Add or correct anything we missed."
        action={editing !== 'new' && <Button size="sm" variant="secondary" onClick={() => setEditing('new')}><Plus size={15} aria-hidden="true" /> Add</Button>}
      />
      {editing === 'new' && (
        <div className="mb-4">
          <EducationForm initial={EMPTY_EDUCATION} onCancel={() => setEditing(null)} onSave={async (d) => { await addEntry('education', d); setEditing(null); }} />
        </div>
      )}
      {education.length === 0 && editing !== 'new' ? (
        <p className="text-sm text-fg-muted">No education yet.</p>
      ) : (
        <ul className="flex flex-col gap-4">
          {education.map((ed: ProfileEducation) =>
            editing === ed.education_id ? (
              <li key={ed.education_id}>
                <EducationForm
                  initial={{ institution: ed.institution, degree: ed.degree, field: ed.field, start_year: ed.start_year ?? null, end_year: ed.end_year ?? null }}
                  onCancel={() => setEditing(null)}
                  onSave={async (d) => { await editEntry('education', ed.education_id, d); setEditing(null); }}
                />
              </li>
            ) : (
              <li key={ed.education_id} className="flex items-start gap-3">
                <div className="min-w-0 flex-1">
                  <p className="text-sm font-semibold">
                    {ed.degree && ed.field ? `${ed.degree} in ${ed.field}` : ed.degree || ed.field || ed.institution}
                  </p>
                  <p className="text-[13px] text-fg-muted">{joinParts(ed.institution, dateRange(ed.start_year, ed.end_year))}</p>
                  <SourceNote source={ed.source} />
                </div>
                <RowActions
                  label={ed.institution}
                  onEdit={() => setEditing(ed.education_id)}
                  onRemove={async () => {
                    setRemoveError(null);
                    try { await removeEntry('education', ed.education_id); } catch (err) { setRemoveError(problem(err)); }
                  }}
                />
              </li>
            )
          )}
        </ul>
      )}
      {removeError && <ErrorAlert className="mt-3" message={removeError} />}
    </Card>
  );
};

// ---------- Projects ----------

const EMPTY_PROJECT: EntryInput<'projects'> = { title: '', description: '', link: undefined, skills: [] };

const ProjectForm: React.FC<{ initial: EntryInput<'projects'>; onSave: (d: EntryInput<'projects'>) => Promise<void>; onCancel: () => void }> = ({
  initial,
  onSave,
  onCancel,
}) => {
  const [d, setD] = useState(initial);
  const [skillsText, setSkillsText] = useState((initial.skills ?? []).join(', '));
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const set = (patch: Partial<EntryInput<'projects'>>) => setD((x) => ({ ...x, ...patch }));
  return (
    <form
      className="flex flex-col gap-3 rounded-xl border border-line bg-soft p-4"
      onSubmit={async (e) => {
        e.preventDefault();
        if (!d.title.trim()) return setError('Please give the project a name.');
        const skills = [...new Set(skillsText.split(',').map((s) => s.trim()).filter(Boolean))].slice(0, 30);
        setSaving(true);
        setError(null);
        try {
          await onSave({ ...d, link: d.link?.trim() || undefined, skills });
        } catch (err) {
          setError(problem(err));
          setSaving(false);
        }
      }}
    >
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <Field id="proj-title" label="Project name"><input id="proj-title" className={inputClass} value={d.title} maxLength={200} onChange={(e) => set({ title: e.target.value })} placeholder="e.g. Final year project" /></Field>
        <Field id="proj-link" label="Link" hint="(optional)"><input id="proj-link" className={inputClass} value={d.link ?? ''} maxLength={500} onChange={(e) => set({ link: e.target.value })} placeholder="github.com/you/project" /></Field>
      </div>
      <Field id="proj-desc" label="What it does and your part" hint="(optional)">
        <textarea id="proj-desc" className={cx(inputClass, '!h-auto min-h-20 resize-y py-2.5')} value={d.description} maxLength={3000} onChange={(e) => set({ description: e.target.value })} />
      </Field>
      <Field id="proj-skills" label="Skills used" hint="(separate with commas)">
        <input id="proj-skills" className={inputClass} value={skillsText} onChange={(e) => setSkillsText(e.target.value)} placeholder="React, FastAPI, PostgreSQL" />
      </Field>
      {error && <ErrorAlert message={error} />}
      <FormButtons saving={saving} onCancel={onCancel} />
    </form>
  );
};

export const ProjectsSection: React.FC = () => {
  const { projects, addEntry, editEntry, removeEntry } = useProfile();
  const [editing, setEditing] = useState<string | null>(null);
  const [removeError, setRemoveError] = useState<string | null>(null);
  return (
    <Card>
      <SectionTitle
        title="Projects"
        description="Projects show what you can do. University, personal and freelance projects all count."
        action={editing !== 'new' && <Button size="sm" variant="secondary" onClick={() => setEditing('new')}><Plus size={15} aria-hidden="true" /> Add</Button>}
      />
      {editing === 'new' && (
        <div className="mb-4">
          <ProjectForm initial={EMPTY_PROJECT} onCancel={() => setEditing(null)} onSave={async (d) => { await addEntry('projects', d); setEditing(null); }} />
        </div>
      )}
      {projects.length === 0 && editing !== 'new' ? (
        <p className="text-sm text-fg-muted">No projects yet.</p>
      ) : (
        <ul className="grid grid-cols-1 gap-3 md:grid-cols-2">
          {projects.map((p: ProfileProject) =>
            editing === p.project_id ? (
              <li key={p.project_id} className="md:col-span-2">
                <ProjectForm
                  initial={{ title: p.title, description: p.description, link: p.link ?? undefined, skills: p.skills ?? [] }}
                  onCancel={() => setEditing(null)}
                  onSave={async (d) => { await editEntry('projects', p.project_id, d); setEditing(null); }}
                />
              </li>
            ) : (
              <li key={p.project_id} className="flex items-start gap-2 rounded-xl border border-line p-4">
                <div className="min-w-0 flex-1">
                  <p className="text-sm font-semibold">{p.title}</p>
                  {p.link && <p className="truncate text-[13px] text-fg-muted">{p.link}</p>}
                  {p.description && <p className="mt-1 whitespace-pre-line text-sm text-fg-muted">{p.description}</p>}
                  {p.skills && p.skills.length > 0 && (
                    <div className="mt-2 flex flex-wrap gap-1.5">
                      {p.skills.map((s) => <Badge key={s}>{s}</Badge>)}
                    </div>
                  )}
                  <div className="mt-2"><SourceNote source={p.source} /></div>
                </div>
                <RowActions
                  label={p.title}
                  onEdit={() => setEditing(p.project_id)}
                  onRemove={async () => {
                    setRemoveError(null);
                    try { await removeEntry('projects', p.project_id); } catch (err) { setRemoveError(problem(err)); }
                  }}
                />
              </li>
            )
          )}
        </ul>
      )}
      {removeError && <ErrorAlert className="mt-3" message={removeError} />}
    </Card>
  );
};
