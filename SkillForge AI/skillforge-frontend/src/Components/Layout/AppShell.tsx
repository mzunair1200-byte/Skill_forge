import React, { useEffect, useRef, useState } from 'react';
import {
  Briefcase,
  ChartColumn,
  Compass,
  FileText,
  GraduationCap,
  LayoutTemplate,
  ListChecks,
  LogOut,
  ShieldCheck,
  Menu,
  Target,
  UserRound,
  X,
} from 'lucide-react';
import { LogoMark } from '../UI/Photo';
import { useProfile } from '../../context/ProfileContext';
import ErrorAlert from '../Common/ErrorAlert';
import BuildStage from './BuildStage';
import ThemeButton from './ThemeButton';
import { buttonClass, cx } from '../../utils/ui';
import { isUnbuiltModule, ModuleId } from '../../API_Client/client';
import { isNextPhase } from '../../utils/journey';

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
  | 'account'
  | 'admin'
  | 'login'
  | 'signup';

interface AppShellProps {
  activePage: PageId;
  onNavigate: (page: PageId) => void;
  children: React.ReactNode;
}

// Order follows the system flow: Resume → Skills → Skill gaps → Career → Learning → Portfolio → Job market.
// `module` = the backend module behind the page; pages whose module isn't built yet get an "Example" tag,
// pages of next-phase modules (journey `soon`) a "Soon" tag.
const NAV_ITEMS: Array<{ id: PageId; label: string; icon: React.ElementType; module?: ModuleId }> = [
  { id: 'dashboard', label: 'My journey', icon: Compass },
  { id: 'resume', label: 'Resume', icon: FileText },
  { id: 'profile', label: 'Skills', icon: ListChecks },
  { id: 'gaps', label: 'Skill gaps', icon: Target },
  { id: 'recommendations', label: 'Careers', icon: Briefcase, module: 'recommendations' },
  { id: 'learning', label: 'Learning plan', icon: GraduationCap },
  { id: 'portfolio', label: 'Portfolio', icon: LayoutTemplate, module: 'portfolio' },
  { id: 'market', label: 'Job market', icon: ChartColumn, module: 'market' },
];

/** The app's layout: a left sidebar (top bar + slide-in menu on small screens) and the page. */
export const AppShell: React.FC<AppShellProps> = ({ activePage, onNavigate, children }) => {
  const { account, isGuest, profile, loading, error, mockMode, toggleMockMode, logout } = useProfile();
  const [menuOpen, setMenuOpen] = useState(false);
  const [loggingOut, setLoggingOut] = useState(false);
  const drawerRef = useRef<HTMLDivElement>(null);
  const menuButtonRef = useRef<HTMLButtonElement>(null);

  const go = (id: PageId) => {
    setMenuOpen(false);
    onNavigate(id); // BuildStage scrolls the new page to the top
  };

  // Small screens: the menu closes on Escape and takes focus while open.
  useEffect(() => {
    if (!menuOpen) return;
    drawerRef.current?.querySelector<HTMLElement>('button, a')?.focus();
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setMenuOpen(false);
        menuButtonRef.current?.focus();
      }
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [menuOpen]);

  const sidebar = (
    <div className="flex h-full flex-col gap-5 px-3 py-5">
      <button type="button" onClick={() => go('landing')} className="flex items-center gap-2 self-start rounded-xl px-3" aria-label="SkillForge home">
        <LogoMark className="h-5 w-5 text-accent" />
        <span className="text-[17px] font-semibold tracking-tight">SkillForge</span>
      </button>

      <nav aria-label="Main" className="flex-1 overflow-y-auto">
        <ul className="flex flex-col gap-0.5">
          {NAV_ITEMS.map((item) => {
            const active = activePage === item.id;
            const Icon = item.icon;
            return (
              <li key={item.id}>
                <button
                  type="button"
                  onClick={() => go(item.id)}
                  aria-current={active ? 'page' : undefined}
                  className={cx(
                    'relative flex h-10 w-full items-center gap-3 rounded-lg px-3 text-left text-sm font-medium transition-colors',
                    active ? 'bg-subtle text-fg' : 'text-fg-muted hover:bg-subtle hover:text-fg'
                  )}
                >
                  {active && <span className="absolute inset-y-2 left-0 w-0.5 rounded-full bg-accent" aria-hidden="true" />}
                  <Icon size={17} className={active ? 'text-accent-text' : 'text-fg-subtle'} aria-hidden="true" />
                  <span className="flex-1">{item.label}</span>
                  {isNextPhase(item.id) ? (
                    <span className="rounded-full border border-line px-1.5 py-px text-[10px] font-medium text-fg-subtle">Soon</span>
                  ) : item.module && isUnbuiltModule(item.module) && (
                    <span className="rounded-full border border-line px-1.5 py-px text-[10px] font-medium text-fg-subtle">Example</span>
                  )}
                </button>
              </li>
            );
          })}
        </ul>
        {/* Phase F6: only admins see this link (the server answers 404 to everyone else) */}
        {account?.is_admin && (
          <div className="mt-4 border-t border-line pt-4">
            <button
              type="button"
              onClick={() => go('admin')}
              aria-current={activePage === 'admin' ? 'page' : undefined}
              className={cx(
                'relative flex h-10 w-full items-center gap-3 rounded-lg px-3 text-left text-sm font-medium transition-colors',
                activePage === 'admin' ? 'bg-subtle text-fg' : 'text-fg-muted hover:bg-subtle hover:text-fg'
              )}
            >
              {activePage === 'admin' && <span className="absolute inset-y-2 left-0 w-0.5 rounded-full bg-accent" aria-hidden="true" />}
              <ShieldCheck size={17} className={activePage === 'admin' ? 'text-accent-text' : 'text-fg-subtle'} aria-hidden="true" />
              Admin
            </button>
          </div>
        )}
      </nav>

      {/* Kept small so the eight links never need a scroll box at 100% zoom on a 1366 × 768 laptop.
          The "Example data" switch (a developer setting) lives on the Account page. */}
      {account && (
        <div className="flex flex-col gap-2 border-t border-line pt-4">
          {mockMode && (
            <button
              type="button"
              onClick={() => go('account')}
              title="Example data is on. Turn it off on the Account page."
              className="self-start rounded-full border border-line px-2 py-px text-[11px] font-medium text-fg-subtle hover:text-fg"
            >
              Example data is on
            </button>
          )}
          <div className="flex items-center gap-1">
            <button
              type="button"
              onClick={() => go('account')}
              aria-current={activePage === 'account' ? 'page' : undefined}
              aria-label={isGuest ? 'Your account: guest' : `Your account: ${account.name}`}
              className="flex min-w-0 flex-1 items-center gap-3 rounded-lg px-2 py-1.5 text-left hover:bg-subtle aria-[current=page]:bg-subtle"
            >
              {isGuest ? (
                <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-line-strong text-fg-muted" aria-hidden="true">
                  <UserRound size={16} />
                </span>
              ) : (
                <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-accent-strong text-[13px] font-medium text-accent-fg" aria-hidden="true">
                  {account.name.charAt(0).toUpperCase()}
                </span>
              )}
              <span className="min-w-0">
                <span className="block truncate text-sm font-medium">{isGuest ? 'Guest' : account.name}</span>
                <span className="block truncate text-[12px] text-fg-muted">{isGuest ? 'Saved on this browser only' : account.email}</span>
              </span>
            </button>
            {!isGuest && (
              <button
                type="button"
                disabled={loggingOut}
                onClick={() => {
                  setLoggingOut(true);
                  void logout();
                }}
                aria-label={loggingOut ? 'Logging out' : 'Log out'}
                title="Log out"
                className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full text-fg-muted hover:bg-subtle hover:text-fg"
              >
                <LogOut size={16} aria-hidden="true" />
              </button>
            )}
          </div>
          {isGuest && (
            <button type="button" onClick={() => go('signup')} className={buttonClass('primary', 'sm', 'w-full')}>
              Sign up to save your progress
            </button>
          )}
        </div>
      )}
    </div>
  );

  return (
    <div className="min-h-screen bg-page">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded-xl focus:bg-surface focus:px-4 focus:py-2"
      >
        Skip to content
      </a>

      {/* Large screens: fixed sidebar */}
      <aside className="fixed inset-y-0 left-0 z-30 hidden w-64 border-r border-line bg-soft lg:block">{sidebar}</aside>

      {/* Small screens: top bar with a menu button */}
      <header className="sticky top-0 z-30 flex items-center gap-3 border-b border-line bg-page/90 px-4 py-3 backdrop-blur-md lg:hidden">
        <button type="button" onClick={() => go('landing')} className="flex items-center gap-2 rounded-xl" aria-label="SkillForge home">
          <LogoMark className="h-5 w-5 text-accent" />
          <span className="text-[17px] font-semibold tracking-tight">SkillForge</span>
        </button>
        <ThemeButton className="ml-auto" />
        <button
          ref={menuButtonRef}
          type="button"
          onClick={() => setMenuOpen(true)}
          aria-expanded={menuOpen}
          aria-controls="mobile-menu"
          className="flex h-9 items-center gap-2 rounded-full px-3 text-sm font-medium hover:bg-subtle"
        >
          <Menu size={18} aria-hidden="true" />
          Menu
        </button>
      </header>

      {menuOpen && (
        <div className="fixed inset-0 z-40 lg:hidden">
          <div className="absolute inset-0 bg-zinc-950/40" onClick={() => setMenuOpen(false)} aria-hidden="true" />
          <div
            ref={drawerRef}
            id="mobile-menu"
            role="dialog"
            aria-modal="true"
            aria-label="Menu"
            className="absolute inset-y-0 left-0 w-72 max-w-[85vw] border-r border-line bg-soft shadow-xl"
          >
            <button
              type="button"
              onClick={() => setMenuOpen(false)}
              aria-label="Close menu"
              className="absolute right-3 top-4 flex h-9 w-9 items-center justify-center rounded-full text-fg-muted hover:bg-subtle"
            >
              <X size={18} aria-hidden="true" />
            </button>
            {sidebar}
          </div>
        </div>
      )}

      <div className="relative flex min-h-screen flex-col lg:pl-64">
        {/* Large screens: the theme button sits at the top right, as on the landing page. It floats instead of taking
            its own row, so pages start higher (Phase F1, 100% zoom on a laptop). */}
        <div className="absolute right-6 top-5 z-10 hidden lg:block">
          <ThemeButton />
        </div>
        <main id="main-content" className="mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-8 sm:py-10 lg:pt-8">
          {/* The profile could not load (e.g. server unreachable): say so on every page. */}
          {!profile && !loading && error && (
            <ErrorAlert
              className="mb-6"
              title="We couldn't load your profile"
              message={`${error}${mockMode ? '' : ' You can also look around with example data instead of the server.'}`}
              onRetry={() => window.location.reload()}
            />
          )}
          {!profile && !loading && error && !mockMode && (
            <button type="button" onClick={() => toggleMockMode(true)} className={buttonClass('secondary', 'sm', '-mt-3 mb-6')}>
              Use example data
            </button>
          )}
          {/* Example data is remembered in the browser, so say so on every page with a one-click way back
              (a teammate thought the job board had shrunk to 8 posts: it was the example data). */}
          {mockMode && (
            <div role="status" className="mb-6 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-warning/40 bg-warning-soft px-4 py-3 text-sm">
              <span>
                <span className="font-semibold">You’re looking at example data.</span> Nothing here is yours and nothing is saved to the server.
              </span>
              <button type="button" onClick={() => toggleMockMode(false)} className={buttonClass('secondary', 'sm')}>
                Use my real data
              </button>
            </div>
          )}
          {/* Phase M1: every page builds itself (named cursors drag out each section); off under reduced motion. */}
          <BuildStage pageKey={activePage}>{children}</BuildStage>
        </main>

        <footer className="border-t border-line">
          <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 py-6 text-[13px] text-fg-muted sm:px-8">
            <span>© SkillForge AI · COMSATS University Islamabad, Wah Campus</span>
            <span>Results are guidance, not guarantees.</span>
          </div>
        </footer>
      </div>
    </div>
  );
};

export default AppShell;
