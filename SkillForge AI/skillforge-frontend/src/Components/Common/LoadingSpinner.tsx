import React from 'react';
import { Loader2 } from 'lucide-react';

interface LoadingSpinnerProps {
  message?: string;
}

/** Spinner with a short message. (The resume analysis uses Resume/AnalysisAgents, which shows real stages.) */
export const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({ message = 'Loading…' }) => (
  <div role="status" aria-live="polite" className="flex flex-col items-center justify-center gap-4 px-4 py-16 text-center">
    <Loader2 size={28} className="animate-spin text-fg motion-reduce:animate-none" aria-hidden="true" />
    <p className="text-[15px] font-semibold">{message}</p>
  </div>
);

export default LoadingSpinner;
