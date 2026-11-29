import { useState, useEffect } from 'react';
import { ProfileProvider } from './context/ProfileContext';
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

function AppContent() {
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

  const renderActivePage = () => {
    switch (activePage) {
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
