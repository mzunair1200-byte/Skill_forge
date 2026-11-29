import React, { useEffect, useState } from 'react';
import { Loader2 } from 'lucide-react';
import { ProgressBar } from '../UI/primitives';

interface LoadingSpinnerProps {
  message?: string;
  /** Optional list of stages shown one after another while waiting. */
  stageSteps?: string[];
  durationEstimateSeconds?: number;
}

// Stages for the resume analysis. Other screens pass their own stages or none at all.
// eslint-disable-next-line react/only-export-components
export const RESUME_ANALYSIS_STAGES = [
  'Reading your resume…',
  'Finding sections like experience and education…',
  'Picking out your skills…',
  'Matching skill names to our skill list…',
  'Calculating your resume score…',
];

export const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({
  message = 'Loading…',
  stageSteps = [],
  durationEstimateSeconds = 12,
}) => {
  const [stageIndex, setStageIndex] = useState(0);
  const [progress, setProgress] = useState(8);

  useEffect(() => {
    if (stageSteps.length === 0) return;
    const stepMs = (durationEstimateSeconds * 1000) / stageSteps.length;
    const stageTimer = setInterval(() => {
      setStageIndex((i) => Math.min(i + 1, stageSteps.length - 1));
    }, stepMs);
    const progressTimer = setInterval(() => {
      setProgress((p) => Math.min(p + 4, 92));
    }, (durationEstimateSeconds * 1000) / 25);
    return () => {
      clearInterval(stageTimer);
      clearInterval(progressTimer);
    };
  }, [stageSteps.length, durationEstimateSeconds]);

  return (
    <div role="status" aria-live="polite" className="flex flex-col items-center justify-center gap-4 px-4 py-16 text-center">
      <Loader2 size={28} className="animate-spin text-fg" aria-hidden="true" />
      <p className="text-[15px] font-semibold">{message}</p>
      {stageSteps.length > 0 && (
        <div className="flex w-full max-w-sm flex-col gap-2">
          <ProgressBar value={progress} label="Progress" />
          <p className="text-sm text-fg-muted">{stageSteps[stageIndex]}</p>
        </div>
      )}
    </div>
  );
};

export default LoadingSpinner;
