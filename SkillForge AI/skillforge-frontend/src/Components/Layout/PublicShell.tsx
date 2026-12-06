import React from 'react';
import { LogoMark } from '../UI/Photo';
import { useProfile } from '../../context/ProfileContext';
import { PageId } from './AppShell';
import { buttonClass } from '../../utils/ui';
import ThemeButton from './ThemeButton';

interface PublicShellProps {
  activePage: PageId;
  onNavigate: (page: PageId) => void;
  children: React.ReactNode;
}

/**
 * Layout for the pages outside the app (landing, log in, sign up): a light top bar instead of the sidebar.
 * "Get started" opens the app; a guest account is created there if needed.
 */
export const PublicShell: React.FC<PublicShellProps> = ({ activePage, onNavigate, children }) => {
  const { account, isGuest } = useProfile();
  const member = account && !isGuest;

  return (
    <div className="flex min-h-screen flex-col bg-page">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded-xl focus:bg-surface focus:px-4 focus:py-2"
      >
        Skip to content
      </a>

      <header className="sticky top-0 z-30 border-b border-line bg-page/90 backdrop-blur-md">
        <div className="mx-auto flex max-w-6xl items-center gap-2 px-4 py-3 sm:px-6">
          <button type="button" onClick={() => onNavigate('landing')} className="mr-auto flex items-center gap-2 rounded-xl" aria-label="SkillForge home">
            <LogoMark className="h-6 w-6" />
            <span className="text-[17px] font-semibold tracking-tight">SkillForge</span>
          </button>

          <ThemeButton />
          {!member && activePage !== 'login' && (
            <button type="button" onClick={() => onNavigate('login')} className={buttonClass('ghost', 'sm')}>
              Log in
            </button>
          )}
          <button type="button" onClick={() => onNavigate(account ? 'dashboard' : 'resume')} className={buttonClass('primary', 'sm')}>
            {account ? 'Open SkillForge' : 'Get started'}
          </button>
        </div>
      </header>

      <main id="main-content" className="mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-6 sm:py-10">
        {children}
      </main>

      {/* Footer (2026-12-06): logo + one line, links to the tools, and the project credit. */}
      <footer className="border-t border-line">
        <div className="mx-auto grid max-w-6xl grid-cols-1 gap-10 px-4 py-12 text-[13px] sm:grid-cols-2 sm:px-6 lg:grid-cols-[2fr_1fr_1fr]">
          <div>
            <div className="flex items-center gap-2">
              <LogoMark className="h-6 w-6" />
              <span className="text-[15px] font-semibold tracking-tight text-fg">SkillForge</span>
            </div>
            <p className="mt-3 max-w-xs leading-relaxed text-fg-muted">Upload, analyse, upskill, grow. Free career guidance for students, from your resume to a clear plan.</p>
          </div>
          <nav aria-label="Tools">
            <p className="font-medium text-fg">Tools</p>
            <ul className="mt-3 flex flex-col gap-2 text-fg-muted">
              {([
                ['resume', 'Resume check'],
                ['gaps', 'Skill gaps and job posts'],
                ['recommendations', 'Career matches'],
                ['learning', 'Learning plan'],
              ] as const).map(([page, label]) => (
                <li key={page}>
                  <button type="button" onClick={() => onNavigate(page)} className="hover:text-fg hover:underline underline-offset-4">{label}</button>
                </li>
              ))}
            </ul>
          </nav>
          <div>
            <p className="font-medium text-fg">Project</p>
            <p className="mt-3 leading-relaxed text-fg-muted">Final year project, COMSATS University Islamabad, Wah Campus.</p>
            <p className="mt-2 leading-relaxed text-fg-muted">Results are guidance, not guarantees.</p>
          </div>
        </div>
        <div className="mx-auto max-w-6xl border-t border-line px-4 py-5 text-[12px] text-fg-subtle sm:px-6">© SkillForge AI</div>
      </footer>
    </div>
  );
};

export default PublicShell;
