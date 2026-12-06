import React from 'react';
import { Info } from 'lucide-react';
import { isUnbuiltModule, ModuleId } from '../../API_Client/client';
import { cx } from '../../utils/ui';

interface ExampleDataNoteProps {
  module: ModuleId;
  /** Shorter one-line version for use inside a card. */
  compact?: boolean;
  className?: string;
}

/**
 * Says that this part shows example data because it is still being built.
 * Hidden when the module is live, and when the "Example data" switch (Account page) is on
 * (then every page is example data on purpose).
 */
export const ExampleDataNote: React.FC<ExampleDataNoteProps> = ({ module, compact = false, className = '' }) => {
  if (!isUnbuiltModule(module)) return null;
  if (compact) {
    return (
      <p role="note" className={cx('mb-3 flex items-start gap-1.5 text-[13px] text-fg-muted', className)}>
        <Info size={14} className="mt-0.5 shrink-0" aria-hidden="true" />
        <span>Example data. This part is currently being built.</span>
      </p>
    );
  }
  return (
    <div
      role="note"
      className={cx('flex items-start gap-2.5 rounded-xl border border-line bg-soft px-4 py-3 text-sm', className)}
    >
      <Info size={16} className="mt-0.5 shrink-0 text-fg-muted" aria-hidden="true" />
      <p className="text-fg-muted">
        <span className="font-semibold text-fg">This is example data.</span> This part of SkillForge is currently
        being built, so what you see here is sample data, not your own results.
      </p>
    </div>
  );
};

export default ExampleDataNote;
