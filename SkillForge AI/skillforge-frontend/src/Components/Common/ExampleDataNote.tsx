import React from 'react';
import { Info } from 'lucide-react';
import { isMockMode, isModuleLive, ModuleId } from '../../API_Client/client';
import { cx } from '../../utils/ui';

interface ExampleDataNoteProps {
  module: ModuleId;
  className?: string;
}

/**
 * Says that this page shows example data because its part of SkillForge isn't built yet.
 * Hidden when the module is live, and when the header "Example data" switch is on
 * (then every page is example data on purpose).
 */
export const ExampleDataNote: React.FC<ExampleDataNoteProps> = ({ module, className = '' }) => {
  if (isMockMode() || isModuleLive(module)) return null;
  return (
    <p
      role="note"
      className={cx(
        'flex items-start gap-2 rounded-xl border border-line bg-soft px-4 py-3 text-sm text-fg-muted',
        className,
      )}
    >
      <Info size={16} className="mt-0.5 shrink-0" aria-hidden="true" />
      <span>This page shows example data. This part of SkillForge is still being built.</span>
    </p>
  );
};

export default ExampleDataNote;
