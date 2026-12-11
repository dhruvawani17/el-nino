import { useEffect, useState } from 'react';
import HeroSection from './components/HeroSection';
import AnalysisPage from './components/AnalysisPage';
import ForecastPage from './components/ForecastPage';
import ScenarioPage from './components/ScenarioPage';
import ComparisonPage from './components/ComparisonPage';
import EarlyWarningPage from './components/EarlyWarningPage';
import IndiaMapPage from './components/IndiaMapPage';

type Page = 'home' | 'map' | 'analysis' | 'forecast' | 'scenario' | 'compare' | 'warning';

const VALID_PAGES = new Set<Page>(['home', 'map', 'analysis', 'forecast', 'scenario', 'compare', 'warning']);

function parseHashLocation(): { page: Page; region?: string } {
  if (typeof window === 'undefined') return { page: 'home' };
  const raw = window.location.hash.replace(/^#\/?/, '');
  if (!raw) return { page: 'home' };
  const [pagePart, queryPart] = raw.split('?');
  const page = VALID_PAGES.has(pagePart as Page) ? (pagePart as Page) : 'home';
  const params = new URLSearchParams(queryPart || '');
  const region = params.get('region') || undefined;
  return { page, region };
}

function writeHashLocation(page: Page, region?: string) {
  if (typeof window === 'undefined') return;
  const nextHash =
    page === 'home'
      ? ''
      : region && (page === 'forecast' || page === 'analysis')
      ? `#${page}?region=${encodeURIComponent(region)}`
      : `#${page}`;
  if (window.location.hash !== nextHash) {
    if (nextHash) {
      window.location.hash = nextHash;
    } else {
      window.history.pushState(null, '', window.location.pathname + window.location.search);
    }
  }
}

const NAV = [
  { id: 'home' as Page, label: 'Home' },
  { id: 'map' as Page, label: 'India Risk Map' },
  { id: 'analysis' as Page, label: 'Risk Analysis' },
  { id: 'forecast' as Page, label: '3-Year AI Forecast' },
  { id: 'scenario' as Page, label: 'Scenario' },
  { id: 'compare' as Page, label: 'Compare' },
  { id: 'warning' as Page, label: 'Early Warning' },
];

export default function App() {
  const initial = parseHashLocation();
  const [page, setPage] = useState<Page>(initial.page);
  const [selectedForecastRegion, setSelectedForecastRegion] = useState<string>(
    initial.page === 'forecast' && initial.region ? initial.region : 'Bihar'
  );
  const [selectedAnalysisRegion, setSelectedAnalysisRegion] = useState<string>(
    initial.page === 'analysis' && initial.region ? initial.region : 'Bihar'
  );

  useEffect(() => {
    const onHashChange = () => {
      const parsed = parseHashLocation();
      setPage(parsed.page);
      if (parsed.page === 'forecast' && parsed.region) {
        setSelectedForecastRegion(parsed.region);
      } else if (parsed.page === 'analysis' && parsed.region) {
        setSelectedAnalysisRegion(parsed.region);
      }
    };
    window.addEventListener('hashchange', onHashChange);
    return () => window.removeEventListener('hashchange', onHashChange);
  }, []);

  const goToPage = (nextPage: Page, region?: string) => {
    setPage(nextPage);
    if (nextPage === 'forecast') {
      const target = region || selectedForecastRegion;
      if (region) setSelectedForecastRegion(region);
      writeHashLocation(nextPage, target);
    } else if (nextPage === 'analysis') {
      const target = region || selectedAnalysisRegion;
      if (region) setSelectedAnalysisRegion(region);
      writeHashLocation(nextPage, target);
    } else {
      writeHashLocation(nextPage);
    }
  };

  const navigateToForecast = (reg: string) => goToPage('forecast', reg);

  const navigateToAnalysis = (reg: string) => goToPage('analysis', reg);

  const navigateToCompare = (_reg: string) => goToPage('compare');

  return (
    <div className="min-h-screen bg-white text-[#000000]">
      {/* Top bar */}
      {page !== 'home' && (
        <nav className="fixed top-0 left-0 right-0 z-50 bg-white/80 backdrop-blur-md border-b border-[#F0F0F0]">
          <div className="max-w-7xl mx-auto flex items-center justify-between px-6 sm:px-8 py-3.5">
            <button
              onClick={() => goToPage('home')}
              className="text-xl tracking-tight text-[#000000] cursor-pointer flex items-center gap-2"
              style={{ fontFamily: "'Instrument Serif', serif" }}
            >
              <span>El Niño</span>
              <span className="text-[#6F6F6F] text-xs font-normal" style={{ fontFamily: "'Inter', sans-serif" }}>
                Risk Intelligence
              </span>
            </button>
            <div className="flex items-center gap-1 overflow-x-auto">
              {NAV.filter(n => n.id !== 'home').map((n) => (
                <button
                  key={n.id}
                  onClick={() => goToPage(n.id)}
                  className={`px-3.5 py-1.5 rounded-full text-xs font-medium transition-all cursor-pointer whitespace-nowrap ${
                    page === n.id
                      ? 'bg-[#000000] text-white'
                      : 'text-[#6F6F6F] hover:text-[#000000] hover:bg-[#F5F5F5]'
                  }`}
                  style={{ fontFamily: "'Inter', sans-serif" }}
                >
                  {n.label}
                </button>
              ))}
            </div>
          </div>
        </nav>
      )}

      {/* Pages */}
      {page === 'home' && <HeroSection onNavigate={(p) => goToPage(p as Page)} />}
      {page === 'map' && (
        <IndiaMapPage
          onNavigateToAnalysis={navigateToAnalysis}
          onNavigateToForecast={navigateToForecast}
          onNavigateToCompare={navigateToCompare}
        />
      )}
      {page === 'analysis' && (
        <AnalysisPage
          initialRegion={selectedAnalysisRegion}
          onNavigateToForecast={navigateToForecast}
        />
      )}
      {page === 'forecast' && <ForecastPage initialRegion={selectedForecastRegion} />}
      {page === 'scenario' && <ScenarioPage />}
      {page === 'compare' && <ComparisonPage />}
      {page === 'warning' && <EarlyWarningPage />}
    </div>
  );
}
