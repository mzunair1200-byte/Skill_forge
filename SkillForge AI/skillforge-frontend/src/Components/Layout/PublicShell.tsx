import React from 'react';
import { Moon, Sun } from 'lucide-react';
import { LogoMark } from '../UI/Photo';
import { useProfile } from '../../context/ProfileContext';
import { PageId } from './AppShell';
import { buttonClass } from '../../utils/ui';
import { useTheme } from '../../utils/theme';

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
  const { isDark, toggleTheme } = useTheme();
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
            <LogoMark className="h-5 w-5 text-accent" />
            <span className="text-[17px] font-semibold tracking-tight">SkillForge</span>
          </button>

          <button
            type="button"
            onClick={toggleTheme}
            aria-label={isDark ? 'Switch to light theme' : 'Switch to dark theme'}
            className="flex h-9 w-9 items-center justify-center rounded-full text-fg-muted hover:bg-subtle hover:text-fg"
          >
            {isDark ? <Sun size={16} aria-hidden="true" /> : <Moon size={16} aria-hidden="true" />}
          </button>
          {!member && activePage !== 'login' && (
            <button type="button" onClick={() => onNavigate('login')} className={buttonClass('ghost', 'sm')}>
              Log in
            </button>
          )}
          <button type="button" onClick={() => onNavigate('dashboard')} className={buttonClass('primary', 'sm')}>
            {account ? 'Open SkillForge' : 'Get started'}
          </button>
        </div>
      </header>

      <main id="main-content" className="mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-6 sm:py-10">
        {children}
      </main>

      <footer className="border-t border-line">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 py-6 text-[13px] text-fg-muted sm:px-6">
          <span>© SkillForge AI · COMSATS University Islamabad, Wah Campus</span>
          <span>Results are guidance, not guarantees.</span>
        </div>
      </footer>
    </div>
  );
};

export default PublicShell;
