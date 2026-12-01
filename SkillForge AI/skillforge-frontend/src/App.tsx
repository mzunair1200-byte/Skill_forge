import { useState, useEffect } from 'react';
import { ProfileProvider, useProfile } from './context/ProfileContext';
import AppShell, { PageId } from './Components/Layout/AppShell';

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
  login: 'Log in | SkillForge',
  signup: 'Sign up | SkillForge',
};

// Pages anyone can open. Every other page needs a login (FR-02).
const PUBLIC_PAGES: PageId[] = ['landing', 'login', 'signup'];

function AppContent() {
  const { account, authReady } = useProfile();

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

  // Opening Log in / Sign up while already logged in (e.g. a bookmark) goes to the journey instead.
  useEffect(() => {
    // eslint-disable-next-line react/set-state-in-effect -- one-time redirect once the saved login is known
    if (authReady && account && (activePage === 'login' || activePage === 'signup')) handleNavigate('dashboard');
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [authReady]);

  const renderActivePage = () => {
    // Logged out on a members-only page: show Log in, then come back to this page.
    if (!PUBLIC_PAGES.includes(activePage) && !account) {
      if (!authReady) return <LoadingSpinner message="Loading…" />;
      return <LoginPage onNavigate={handleNavigate} returnTo={activePage} />;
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
        return <PortfolioAdvisorPage onNavigate={handleNavigate} />;
      case 'market':
        return <MarketAnalyticsPage onNavigate={handleNavigate} />;
      default:
        return <LandingPage onNavigate={handleNavigate} />;
    }
  };

  return (
    <AppShell activePage={activePage} onNavigate={handleNavigate}>
      {renderActivePage()}
    </AppShell>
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
