import React, { useCallback, useRef, useState } from 'react';
import { Check, FileText, UploadCloud, X } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';
import { PageId } from '../Components/Layout/AppShell';
import AtsScoreCard from '../Components/Resume/AtsScoreCard';
import SkillReviewList from '../Components/Resume/SkillReviewList';
import CompleteProfileCard from '../Components/Resume/CompleteProfileCard';
import AnalysisAgents from '../Components/Resume/AnalysisAgents';
import ErrorAlert from '../Components/Common/ErrorAlert';
import StepFooter from '../Components/Journey/StepFooter';
import { Button, Card, PageHeader } from '../Components/UI/primitives';
import { cx } from '../utils/ui';
import { stepLabel } from '../utils/journey';
import * as api from '../API_Client/skillforgeApi';
import { isModuleLive } from '../API_Client/client';
import type { AnalysisStage } from '../API_Client/types';

interface ResumeAnalyzerPageProps {
  onNavigate: (page: PageId) => void;
}

const MAX_SIZE_BYTES = 5 * 1024 * 1024; // 5 MB

/** Checks type, size and emptiness before upload. Returns an error message or null. */
function validateFile(file: File): string | null {
  const ext = file.name.split('.').pop()?.toLowerCase();
  if (ext !== 'pdf' && ext !== 'docx') return 'Please upload a PDF or Word (.docx) file.';
  if (file.size > MAX_SIZE_BYTES) return 'This file is larger than 5 MB. Please upload a smaller file.';
  if (file.size < 50) return 'This file looks empty or damaged. Please try another file.';
  return null;
}

function formatSize(bytes: number): string {
  return bytes > 1024 * 1024 ? `${(bytes / (1024 * 1024)).toFixed(1)} MB` : `${Math.max(1, Math.round(bytes / 1024))} KB`;
}

export const ResumeAnalyzerPage: React.FC<ResumeAnalyzerPageProps> = ({ onNavigate }) => {
  const { profile, atsResult, skills, setAtsResult, setSkills, reloadProfileDetails, confirmSkill, editSkill, discardSkill, addSkill, mockMode } = useProfile();
  const inputRef = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [dragging, setDragging] = useState(false);
  // While analysing: the processing view (stages null = the request is still running).
  const [processing, setProcessing] = useState<{ stages: AnalysisStage[] | null; waitingText: string } | null>(null);
  const analyzing = processing !== null;
  const finishProcessing = useCallback(() => setProcessing(null), []);
  const [error, setError] = useState<string | null>(null);

  const pickFile = (f: File | undefined) => {
    if (!f) return;
    const problem = validateFile(f);
    setError(problem);
    setFile(problem ? null : f);
  };

  const runAnalysis = async (selected: File | null) => {
    if (!profile) return;
    setError(null);
    try {
      if (selected) {
        setProcessing({ stages: null, waitingText: 'Uploading your file' });
        await api.uploadResume(profile.profile_id, selected);
      }
      setProcessing({ stages: null, waitingText: 'Reading and analysing your resume' });
      const result = await api.analyzeResume(profile.profile_id);
      setAtsResult(result.ats_result);
      setSkills(result.extracted_skills);
      void reloadProfileDetails(); // the analysis also saved education, experience and projects
      setFile(null);
      // Play back the real stages; the results appear when the playback ends or is skipped.
      setProcessing({ stages: result.stages ?? [], waitingText: '' });
    } catch (err) {
      setProcessing(null);
      setError(err instanceof Error && err.message ? err.message : 'We couldn’t read your resume. Please check the file and try again.');
    }
  };

  // Example-data mode only: analyse a built-in sample so the flow can be tried without a file.
  const trySample = () => {
    const sample = new File(['%PDF-1.4 sample resume with skills, experience and education sections'], 'sample_resume.pdf', {
      type: 'application/pdf',
    });
    runAnalysis(sample);
  };

  const flagged = skills.filter((s) => !s.confirmed_by_user).length;

  // The selected file, ready to analyse (shared by the big upload box and the small re-upload button).
  const fileRow = file && (
    <div className="flex flex-wrap items-center gap-3 rounded-xl border border-line p-3">
      <FileText size={20} className="text-fg-muted" aria-hidden="true" />
      <div className="min-w-0 flex-1">
        <p className="truncate text-sm font-medium">{file.name}</p>
        <p className="text-[13px] text-fg-muted">{formatSize(file.size)}</p>
      </div>
      <Button variant="ghost" size="sm" onClick={() => setFile(null)} aria-label="Remove file">
        <X size={16} aria-hidden="true" />
      </Button>
      <Button onClick={() => runAnalysis(file)}>Analyse resume</Button>
    </div>
  );

  return (
    <div className="flex flex-col gap-8">
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        className="sr-only"
        id="resume-file"
        tabIndex={-1}
        aria-hidden="true"
        onChange={(e) => {
          pickFile(e.target.files?.[0]);
          e.target.value = '';
        }}
      />

      <PageHeader
        eyebrow={stepLabel('resume')}
        title="Check your resume"
        description={
          atsResult
            ? 'Your resume score, tips to improve it, and the skills we found. Upload a new version any time to update them.'
            : 'Upload your resume to get a score out of 100, tips to improve it, and a list of your skills.'
        }
        actions={
          atsResult && !analyzing ? (
            <Button variant="secondary" size="sm" onClick={() => inputRef.current?.click()}>
              <UploadCloud size={16} aria-hidden="true" />
              Upload a new resume
            </Button>
          ) : undefined
        }
      />

      {processing ? (
        <Card>
          <AnalysisAgents
            stages={processing.stages}
            waitingText={processing.waitingText}
            example={!isModuleLive('resume')}
            onDone={finishProcessing}
          />
        </Card>
      ) : atsResult ? (
        /* Already analysed: only show the chosen file or a problem with it. */
        (file || error) && (
          <div className="flex flex-col gap-3">
            {fileRow}
            {error && <ErrorAlert title="Upload problem" message={error} />}
          </div>
        )
      ) : (
        /* First visit: the upload area with what the user will get beside it (no photo tile since Phase F1). */
        <Card>
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-[3fr_2fr] lg:items-center">
            <div
              onDragOver={(e) => {
                e.preventDefault();
                setDragging(true);
              }}
              onDragLeave={() => setDragging(false)}
              onDrop={(e) => {
                e.preventDefault();
                setDragging(false);
                pickFile(e.dataTransfer.files[0]);
              }}
              className={cx(
                'flex flex-col items-center gap-3 rounded-2xl border-2 border-dashed px-6 py-8 text-center transition-colors',
                dragging ? 'border-accent bg-accent-soft' : 'border-line-strong'
              )}
            >
              <span className="flex h-12 w-12 items-center justify-center rounded-full bg-accent-soft text-accent-text">
                <UploadCloud size={22} aria-hidden="true" />
              </span>
              <p className="text-base font-semibold">Drop your resume here</p>
              <p className="text-sm text-fg-muted">PDF or Word (.docx), up to 5 MB</p>
              <div className="mt-1 flex flex-wrap justify-center gap-2">
                <Button variant="secondary" onClick={() => inputRef.current?.click()}>
                  Choose file
                </Button>
                {mockMode && !file && (
                  <Button variant="ghost" onClick={trySample}>
                    Try a sample resume
                  </Button>
                )}
              </div>
            </div>

            <div className="lg:pr-4">
              <p className="text-base font-semibold">What you’ll get</p>
              <ul className="mt-3 flex flex-col gap-2.5 text-sm text-fg-muted">
                {['A resume score out of 100', 'The changes that will help most', 'A list of your skills, ready to review'].map((item) => (
                  <li key={item} className="flex items-start gap-2.5">
                    <Check size={16} className="mt-0.5 shrink-0 text-accent-text" aria-hidden="true" />
                    {item}
                  </li>
                ))}
              </ul>
              <p className="mt-4 text-[13px] text-fg-subtle">Your file is deleted as soon as it has been read.</p>
            </div>
          </div>

          {fileRow && <div className="mt-4">{fileRow}</div>}
          {error && <ErrorAlert className="mt-4" title="Upload problem" message={error} />}
        </Card>
      )}

      {atsResult && !analyzing && (
        <>
          <AtsScoreCard result={atsResult} />
          {/* Phase F4b: asks only what the resume didn't answer; re-checks when the profile changes (the resume fills the education) */}
          <CompleteProfileCard key={profile?.updated_at} onNavigate={onNavigate} />
          <SkillReviewList
            skills={skills}
            onConfirm={confirmSkill}
            onEdit={editSkill}
            onDiscard={discardSkill}
            onAddSkill={addSkill}
          />
          <StepFooter
            text={flagged > 0 ? `Next, check the ${flagged} skills we weren’t sure about and tell us a bit about you.` : 'Next, check your skills and tell us a bit about you.'}
            actionLabel="Review your skills"
            target="profile"
            onNavigate={onNavigate}
          />
        </>
      )}
    </div>
  );
};

export default ResumeAnalyzerPage;
