import React, { useState } from 'react';
import { AlertTriangle, Check, Pencil, Plus, X } from 'lucide-react';
import { ProfileSkill } from '../../API_Client/types';
import { Button, Card, SectionTitle } from '../UI/primitives';
import { inputClass } from '../../utils/ui';
import { staggerStyle } from '../../utils/motion';
import { SKILL_CATEGORIES, SKILL_SOURCE, categoryLabel } from '../../utils/labels';

interface SkillReviewListProps {
  skills: ProfileSkill[];
  onConfirm: (profileSkillId: string) => void;
  onEdit: (profileSkillId: string, newName: string, category?: string) => void;
  onDiscard: (profileSkillId: string) => void;
  onAddSkill: (name: string, category: string) => void;
  className?: string;
}

const CategorySelect: React.FC<{ value: string; onChange: (v: string) => void; id: string }> = ({ value, onChange, id }) => (
  <select id={id} value={value} onChange={(e) => onChange(e.target.value)} className={`${inputClass} sm:w-48`}>
    {SKILL_CATEGORIES.map((c) => (
      <option key={c.value} value={c.value}>
        {c.label}
      </option>
    ))}
  </select>
);

/** Lets the user confirm, fix or remove the skills found in their resume, and add their own. */
export const SkillReviewList: React.FC<SkillReviewListProps> = ({
  skills,
  onConfirm,
  onEdit,
  onDiscard,
  onAddSkill,
  className = '',
}) => {
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editName, setEditName] = useState('');
  const [editCategory, setEditCategory] = useState('other');
  const [newName, setNewName] = useState('');
  const [newCategory, setNewCategory] = useState('backend');
  const [addError, setAddError] = useState<string | null>(null);

  const toReview = skills.filter((s) => !s.confirmed_by_user);
  const confirmed = skills.filter((s) => s.confirmed_by_user);

  const startEdit = (s: ProfileSkill) => {
    setEditingId(s.profile_skill_id);
    setEditName(s.skill_name);
    setEditCategory(s.category || 'other');
  };

  const saveEdit = (e: React.FormEvent) => {
    e.preventDefault();
    if (editingId && editName.trim()) {
      onEdit(editingId, editName.trim(), editCategory);
      setEditingId(null);
    }
  };

  const handleAdd = (e: React.FormEvent) => {
    e.preventDefault();
    const name = newName.trim();
    if (!name) {
      setAddError('Enter a skill name.');
      return;
    }
    if (skills.some((s) => s.skill_name.toLowerCase() === name.toLowerCase())) {
      setAddError(`“${name}” is already in your skills.`);
      return;
    }
    onAddSkill(name, newCategory);
    setNewName('');
    setAddError(null);
  };

  return (
    <Card className={className}>
      <SectionTitle
        title="Your skills"
        description="We use these skills to find your skill gaps and career matches. Check that they are right."
      />

      {toReview.length > 0 && (
        <div className="mb-6 rounded-xl border border-warning/30 bg-warning-soft p-4">
          <p className="mb-3 flex items-center gap-2 text-sm font-semibold text-warning">
            <AlertTriangle size={16} aria-hidden="true" />
            {toReview.length === 1 ? '1 skill needs your review' : `${toReview.length} skills need your review`}
          </p>
          <ul className="sf-stagger flex flex-col gap-2">
            {toReview.map((s, i) => (
              <li key={s.profile_skill_id} style={staggerStyle(i)} className="rounded-xl border border-line bg-surface p-3">
                {editingId === s.profile_skill_id ? (
                  <form onSubmit={saveEdit} className="flex flex-col gap-2 sm:flex-row">
                    <label className="sr-only" htmlFor={`edit-${s.profile_skill_id}`}>Skill name</label>
                    <input id={`edit-${s.profile_skill_id}`} value={editName} onChange={(e) => setEditName(e.target.value)} className={inputClass} />
                    <label className="sr-only" htmlFor={`edit-cat-${s.profile_skill_id}`}>Category</label>
                    <CategorySelect id={`edit-cat-${s.profile_skill_id}`} value={editCategory} onChange={setEditCategory} />
                    <div className="flex gap-2">
                      <Button type="submit">Save</Button>
                      <Button variant="ghost" onClick={() => setEditingId(null)}>Cancel</Button>
                    </div>
                  </form>
                ) : (
                  <div className="flex flex-wrap items-center gap-3">
                    <div className="min-w-0 flex-1">
                      <p className="text-sm font-semibold">{s.skill_name}</p>
                      <p className="text-[13px] text-fg-muted">
                        {s.flagged_reason || 'We weren’t sure this is a skill.'}
                      </p>
                    </div>
                    <div className="flex gap-1.5">
                      <Button size="sm" onClick={() => onConfirm(s.profile_skill_id)}>
                        <Check size={14} aria-hidden="true" /> Keep
                      </Button>
                      <Button size="sm" variant="secondary" onClick={() => startEdit(s)}>
                        <Pencil size={14} aria-hidden="true" /> Edit
                      </Button>
                      <Button size="sm" variant="ghost" onClick={() => onDiscard(s.profile_skill_id)}>
                        Remove
                      </Button>
                    </div>
                  </div>
                )}
              </li>
            ))}
          </ul>
        </div>
      )}

      {confirmed.length > 0 ? (
        <ul className="sf-stagger flex flex-wrap gap-2" aria-label="Confirmed skills">
          {confirmed.map((s, i) =>
            editingId === s.profile_skill_id ? (
              <li key={s.profile_skill_id} className="w-full">
                <form onSubmit={saveEdit} className="flex flex-col gap-2 rounded-xl border border-line p-3 sm:flex-row">
                  <label className="sr-only" htmlFor={`edit-${s.profile_skill_id}`}>Skill name</label>
                  <input id={`edit-${s.profile_skill_id}`} value={editName} onChange={(e) => setEditName(e.target.value)} className={inputClass} />
                  <label className="sr-only" htmlFor={`edit-cat-${s.profile_skill_id}`}>Category</label>
                  <CategorySelect id={`edit-cat-${s.profile_skill_id}`} value={editCategory} onChange={setEditCategory} />
                  <div className="flex gap-2">
                    <Button type="submit">Save</Button>
                    <Button variant="ghost" onClick={() => setEditingId(null)}>Cancel</Button>
                  </div>
                </form>
              </li>
            ) : (
              <li
                key={s.profile_skill_id}
                style={staggerStyle(i)}
                className="group flex items-center gap-1 rounded-full border border-line bg-surface py-1 pl-3 pr-1"
                title={`${categoryLabel(s.category)} · ${SKILL_SOURCE[s.source]}`}
              >
                <span className="text-sm font-medium">{s.skill_name}</span>
                <button
                  type="button"
                  onClick={() => startEdit(s)}
                  aria-label={`Edit ${s.skill_name}`}
                  className="flex h-7 w-7 items-center justify-center rounded-full text-fg-muted hover:bg-subtle hover:text-fg"
                >
                  <Pencil size={13} aria-hidden="true" />
                </button>
                <button
                  type="button"
                  onClick={() => onDiscard(s.profile_skill_id)}
                  aria-label={`Remove ${s.skill_name}`}
                  className="flex h-7 w-7 items-center justify-center rounded-full text-fg-muted hover:bg-subtle hover:text-fg"
                >
                  <X size={14} aria-hidden="true" />
                </button>
              </li>
            )
          )}
        </ul>
      ) : (
        toReview.length === 0 && <p className="text-sm text-fg-muted">No skills yet. Upload your resume or add skills below.</p>
      )}

      <form onSubmit={handleAdd} className="mt-6 border-t border-line pt-5" noValidate>
        <p className="mb-2 text-sm font-semibold">Add a skill</p>
        <div className="flex flex-col gap-2 sm:flex-row">
          <label className="sr-only" htmlFor="new-skill-name">Skill name</label>
          <input
            id="new-skill-name"
            value={newName}
            onChange={(e) => setNewName(e.target.value)}
            placeholder="e.g. Docker"
            className={inputClass}
            aria-invalid={addError ? true : undefined}
            aria-describedby={addError ? 'new-skill-error' : undefined}
          />
          <label className="sr-only" htmlFor="new-skill-category">Category</label>
          <CategorySelect id="new-skill-category" value={newCategory} onChange={setNewCategory} />
          <Button type="submit" variant="secondary">
            <Plus size={16} aria-hidden="true" /> Add
          </Button>
        </div>
        {addError && (
          <p id="new-skill-error" className="mt-2 text-sm text-danger">
            {addError}
          </p>
        )}
      </form>
    </Card>
  );
};

export default SkillReviewList;
