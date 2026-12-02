import React from 'react';
import { Info } from 'lucide-react';
import { cx } from '../../utils/ui';

export type DisclaimerType = 'ats' | 'general' | 'market' | 'sampleMarket';

const TEXT: Record<DisclaimerType, string> = {
  ats: 'This score is our own estimate based on common resume checks. Different hiring systems score resumes differently, so it does not guarantee how any particular employer’s system will rate you.',
  general: 'These results are guidance based on your profile and the job data we have. They are not a guarantee of a job or of any particular outcome.',
  market: 'Market figures come from the job postings we have collected, which may not cover every employer, region or time period.',
  sampleMarket: 'These figures come from sample job posts written for testing SkillForge, not from real employers. They show how this feature works, not the real job market.',
};

interface DisclaimerBannerProps {
  type?: DisclaimerType;
  className?: string;
}

/** Small note explaining that results are guidance, not guarantees. */
export const DisclaimerBanner: React.FC<DisclaimerBannerProps> = ({ type = 'general', className = '' }) => (
  <p className={cx('flex items-start gap-2 text-[13px] leading-relaxed text-fg-muted', className)}>
    <Info size={15} className="mt-0.5 shrink-0" aria-hidden="true" />
    <span>{TEXT[type]}</span>
  </p>
);

export default DisclaimerBanner;
