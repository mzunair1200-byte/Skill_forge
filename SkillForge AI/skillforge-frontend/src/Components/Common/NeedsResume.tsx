import React from 'react';
import { FileText } from 'lucide-react';
import { PageId } from '../Layout/AppShell';
import { Button } from '../UI/primitives';

interface NeedsResumeProps {
  /** What this page will show, e.g. "your skill gaps". */
  what: string;
  onNavigate: (page: PageId) => void;
}

/** Shown on result pages before the user has a resume or any skills, instead of empty results. */
export const NeedsResume: React.FC<NeedsResumeProps> = ({ what, onNavigate }) => (
  <div className="flex flex-col items-center gap-3 rounded-2xl border border-dashed border-line-strong px-6 py-14 text-center">
    <FileText size={22} className="text-fg-subtle" aria-hidden="true" />
    <h2 className="text-lg font-medium tracking-tight">Upload your resume to see {what}</h2>
    <p className="max-w-md text-sm text-fg-muted">
      We need to know your skills first. Upload your resume and we’ll find them for you, or add them yourself if you don’t
      have a resume yet.
    </p>
    <div className="mt-3 flex flex-wrap justify-center gap-2">
      <Button onClick={() => onNavigate('resume')}>Upload my resume</Button>
      <Button variant="secondary" onClick={() => onNavigate('profile')}>
        Add skills by hand
      </Button>
    </div>
  </div>
);

export default NeedsResume;
