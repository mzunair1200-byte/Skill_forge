import { useState, useEffect } from 'react';
import { ProfileProvider, useProfile } from './context/ProfileContext';
import AppShell, { PageId } from './Components/Layout/AppShell';
import PublicShell from './Components/Layout/PublicShell';

// Pages
import LandingPage from './Pages/LandingPage';
import DashboardPage from './Pages/DashboardPage';
import ProfilePage from './Pages/ProfilePage';
import ResumeAnalyzerPage from './Pages/ResumeAnalyzerPage';
import SkillGapPage from './Pages/SkillGapPage';
import RecommendationsPage from './Pages/RecommendationsPage';
import LearningPathPage from './Pages/LearningPathPage';
import PortfolioAdvisorPage from './Pages/PortfolioAdvisorPage';
import MarketAnalyticsPage from './Pages/MarketAnalyticsPage';
import ComingSoonPage from './Pages/ComingSoonPage';
import AccountPage from './Pages/AccountPage';
import AdminPage from './Pages/AdminPage';
import { isNextPhase } from './utils/journey';
import LoginPage from './Pages/LoginPage';
import SignupPage from './Pages/SignupPage';
import LoadingSpinner from './Components/Common/LoadingSpinner';

// Browser tab title per page ("Skill gaps | SkillForge").
const PAGE_TITLES: Record<PageId, string> = {
  landing: 'SkillForge AI | Find and close your skill gaps',
  dashboard: 'My journey | SkillForge',
  resume: 'Resume | SkillForge',
  profile: 'Skills | SkillForge',
  gaps: 'Skill gaps | SkillForge',
  recommendations: 'Careers | SkillForge',
  learning: 'Learning plan | SkillForge',
  portfolio: 'Portfolio | SkillForge',
  market: 'Job market | SkillForge',
  account: 'Account | SkillForge',
  admin: 'Admin | SkillForge',
  login: 'Log in | SkillForge',
  signup: 'Sign up | SkillForge',
};

// Pages outside the app (own top bar, no sidebar). Opening any other page without a login starts a guest account.
const PUBLIC_PAGES: PageId[] = ['landing', 'login', 'signup'];

function AppContent() {
  const { account, isGuest, authReady, authNotice, error, startAsGuest } = useProfile();

  // Read initial hash or default to landing/dashboard
  const getInitialPage = (): PageId => {
    const hash = window.location.hash.replace('#', '') as PageId;
    const validPages: PageId[] = [
      'landing',
      'dashboard',
      'profile',
      'resume',
      'gaps',
      'recommendations',
      'learning',
      'portfolio',
      'market',
      'account',
      'admin',
      'login',
      'signup',
    ];
    return validPages.includes(hash) ? hash : 'landing';
  };

  const [activePage, setActivePage] = useState<PageId>(getInitialPage);

  const handleNavigate = (page: PageId) => {
    setActivePage(page);
    window.location.hash = page;
  };

  // Sync with browser back/forward buttons
  useEffect(() => {
    const handleHashChange = () => {
      const hash = window.location.hash.replace('#', '') as PageId;
      if (hash && hash !== activePage) {
        setActivePage(hash);
      }
    };
    window.addEventListener('hashchange', handleHashChange);
    return () => window.removeEventListener('hashchange', handleHashChange);
  }, [activePage]);

  useEffect(() => {
    document.title = PAGE_TITLES[activePage] ?? PAGE_TITLES.landing;
  }, [activePage]);

  const inApp = !PUBLIC_PAGES.includes(activePage);

  // Opening Log in / Sign up while logged in as a member (e.g. a bookmark) goes to the journey instead.
  // A guest may open both: Sign up saves their progress, Log in switches to an existing account.
  useEffect(() => {
    // eslint-disable-next-line react/set-state-in-effect -- one-time redirect once the saved login is known
    if (authReady && account && !isGuest && (activePage === 'login' || activePage === 'signup')) handleNavigate('dashboard');
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [authReady]);

  // Guest first: opening the app without a login quietly creates a guest account.
  // Not when a member's login has just ended (they are asked to log in again) or the server can't be reached.
  const needsGuest = inApp && authReady && !account && !authNotice && !error;
  useEffect(() => {
    if (needsGuest) void startAsGuest();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [needsGuest]);

  const renderActivePage = () => {
    if (inApp && !account) {
      if (authNotice) return <LoginPage onNavigate={handleNavigate} returnTo={activePage} />;
      if (error) return null; // the shell shows the error with "Try again"
      return <LoadingSpinner message="Getting things ready…" />;
    }
    switch (activePage) {
      case 'login':
        return <LoginPage onNavigate={handleNavigate} />;
      case 'signup':
        return <SignupPage onNavigate={handleNavigate} />;
      case 'landing':
        return <LandingPage onNavigate={handleNavigate} />;
      case 'dashboard':
        return <DashboardPage onNavigate={handleNavigate} />;
      case 'profile':
        return <ProfilePage onNavigate={handleNavigate} />;
      case 'resume':
        return <ResumeAnalyzerPage onNavigate={handleNavigate} />;
      case 'gaps':
        return <SkillGapPage onNavigate={handleNavigate} />;
      case 'recommendations':
        return <RecommendationsPage onNavigate={handleNavigate} />;
      case 'learning':
        return <LearningPathPage onNavigate={handleNavigate} />;
      case 'portfolio':
        return isNextPhase('portfolio') ? <ComingSoonPage page="portfolio" onNavigate={handleNavigate} /> : <PortfolioAdvisorPage onNavigate={handleNavigate} />;
      case 'market':
        return isNextPhase('market') ? <ComingSoonPage page="market" onNavigate={handleNavigate} /> : <MarketAnalyticsPage onNavigate={handleNavigate} />;
      case 'account':
        return <AccountPage onNavigate={handleNavigate} />;
      case 'admin':
        return <AdminPage />;
      default:
        return <LandingPage onNavigate={handleNavigate} />;
    }
  };

  const Shell = inApp ? AppShell : PublicShell;
  return (
    <Shell activePage={activePage} onNavigate={handleNavigate}>
      {renderActivePage()}
    </Shell>
  );
}

export function App() {
  return (
    <ProfileProvider>
      <AppContent />
    </ProfileProvider>
  );
}

export default App;
