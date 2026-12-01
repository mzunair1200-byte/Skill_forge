import React, { useState } from 'react';
import { Moon, Sun } from 'lucide-react';
import { LogoMark } from '../UI/Photo';
import { useProfile } from '../../context/ProfileContext';
import ErrorAlert from '../Common/ErrorAlert';
import AccountMenu from './AccountMenu';
import { buttonClass, cx } from '../../utils/ui';
import { THEME_CHANGE_EVENT } from '../../utils/chartTheme';
import { isUnbuiltModule, ModuleId } from '../../API_Client/client';

export type PageId =
  | 'landing'
  | 'dashboard'
  | 'profile'
  | 'resume'
  | 'gaps'
  | 'recommendations'
  | 'learning'
  | 'portfolio'
  | 'market'
  | 'login'
  | 'signup';

interface AppShellProps {
  activePage: PageId;
  onNavigate: (page: PageId) => void;
  children: React.ReactNode;
}

// Order follows the system flow: Resume → Skills → Skill gaps → Career → Learning → Portfolio → Job market.
// `module` = the backend module behind the page; pages whose module isn't built yet get an "Example" tag.
const NAV_ITEMS: Array<{ id: PageId; label: string; module?: ModuleId }> = [
  { id: 'dashboard', label: 'My journey' },
  { id: 'resume', label: 'Resume' },
  { id: 'profile', label: 'Skills' },
  { id: 'gaps', label: 'Skill gaps' },
  { id: 'recommendations', label: 'Careers', module: 'recommendations' },
  { id: 'learning', label: 'Learning plan' },
  { id: 'portfolio', label: 'Portfolio', module: 'portfolio' },
  { id: 'market', label: 'Job market', module: 'market' },
];

export const AppShell: React.FC<AppShellProps> = ({ activePage, onNavigate, children }) => {
  const { account, profile, loading, error, mockMode, toggleMockMode, logout } = useProfile();
  const [isDark, setIsDark] = useState(() => document.documentElement.getAttribute('data-theme') === 'dark');

  const toggleTheme = () => {
    const next = !isDark;
    setIsDark(next);
    try {
      localStorage.setItem('skillforge_theme', next ? 'dark' : 'light');
    } catch {
      // Storage can be unavailable (private mode); the theme then just isn't remembered.
    }
    if (next) document.documentElement.setAttribute('data-theme', 'dark');
    else document.documentElement.removeAttribute('data-theme');
    window.dispatchEvent(new Event(THEME_CHANGE_EVENT));
  };

  const go = (id: PageId) => {
    onNavigate(id);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div className="flex min-h-screen flex-col bg-page">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-50 focus:rounded-xl focus:bg-surface focus:px-4 focus:py-2"
      >
        Skip to content
      </a>

      <header className="sticky top-0 z-30 border-b border-line bg-page/90 backdrop-blur-md">
        <div className="mx-auto flex max-w-6xl items-center gap-4 px-4 py-3 sm:px-6">
          <button type="button" onClick={() => go('landing')} className="flex items-center gap-2 rounded-xl" aria-label="SkillForge home">
            <LogoMark className="h-5 w-5 text-accent" />
            <span className="text-[17px] font-semibold tracking-tight">SkillForge</span>
          </button>

          <div className="ml-auto flex items-center gap-2">
            <label
              className="flex h-9 cursor-pointer items-center gap-2.5 rounded-full px-3 text-[13px] text-fg-muted hover:bg-subtle"
              title="Use built-in example data instead of the live server"
            >
              <input
                type="checkbox"
                role="switch"
                checked={mockMode}
                onChange={(e) => toggleMockMode(e.target.checked)}
                className="peer sr-only"
              />
              <span
                aria-hidden="true"
                className="relative h-5 w-9 rounded-full bg-line-strong transition-colors peer-checked:bg-accent peer-focus-visible:outline-2 peer-focus-visible:outline-offset-2 peer-focus-visible:outline-fg after:absolute after:left-0.5 after:top-0.5 after:h-4 after:w-4 after:rounded-full after:bg-surface after:transition-transform peer-checked:after:translate-x-4"
              />
              Example data
            </label>
            <button
              type="button"
              onClick={toggleTheme}
              aria-label={isDark ? 'Switch to light theme' : 'Switch to dark theme'}
              className="flex h-9 w-9 items-center justify-center rounded-full text-fg-muted hover:bg-subtle hover:text-fg"
            >
              {isDark ? <Sun size={16} aria-hidden="true" /> : <Moon size={16} aria-hidden="true" />}
            </button>
            {account ? (
              <AccountMenu account={account} onOpenProfile={() => go('profile')} onLogout={logout} />
            ) : (
              <>
                <button type="button" onClick={() => go('login')} className={buttonClass('ghost', 'sm', 'hidden sm:inline-flex')}>
                  Log in
                </button>
                <button type="button" onClick={() => go('signup')} className={buttonClass('primary', 'sm')}>
                  Sign up
                </button>
              </>
            )}
          </div>
        </div>

        {account && (
        <nav aria-label="Main" className="mx-auto max-w-6xl overflow-x-auto px-2 [scrollbar-width:none] sm:px-4">
          <ul className="flex min-w-max gap-1">
            {NAV_ITEMS.map((item) => {
              const active = activePage === item.id;
              return (
                <li key={item.id}>
                  <button
                    type="button"
                    onClick={() => go(item.id)}
                    aria-current={active ? 'page' : undefined}
                    className={cx(
                      'relative h-11 px-3 text-sm font-medium transition-colors',
                      active ? 'text-fg' : 'text-fg-muted hover:text-fg'
                    )}
                  >
                    {item.label}
                    {item.module && isUnbuiltModule(item.module) && (
                      <span className="ml-1.5 rounded-full border border-line px-1.5 py-px align-middle text-[10px] font-medium text-fg-subtle">
                        Example
                      </span>
                    )}
                    {active && <span className="absolute inset-x-3 bottom-0 h-0.5 rounded-full bg-accent" aria-hidden="true" />}
                  </button>
                </li>
              );
            })}
          </ul>
        </nav>
        )}
      </header>

      <main id="main-content" className="mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-6 sm:py-10">
        {/* Logged in but the profile could not load (e.g. server unreachable): say so on every page. */}
        {!profile && !loading && error && (
          <ErrorAlert
            className="mb-6"
            title="We couldn't load your profile"
            message={`${error}${mockMode ? '' : ' You can turn on “Example data” at the top to look around without the server.'}`}
            onRetry={() => window.location.reload()}
          />
        )}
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

export default AppShell;
