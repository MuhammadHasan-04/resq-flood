import { useState } from 'react';
import { AppHeader } from './components/AppHeader';
import { Navigation } from './components/Navigation';
import { copy, districts } from './data/prototypeData';
import type { DistrictId, Language, LayerKey, PageId, RouteMode } from './data/prototypeData';
import { AlertsPage } from './pages/AlertsPage';
import { DetectionPage } from './pages/DetectionPage';
import { EarlyAssessmentPage } from './pages/EarlyAssessmentPage';
import { FundingPage } from './pages/FundingPage';
import { OverviewPage } from './pages/OverviewPage';
import { ReliefPage } from './pages/ReliefPage';
import { ReportsPage } from './pages/ReportsPage';
import { RoutingPage } from './pages/RoutingPage';

export default function App() {
  const [activePage, setActivePage] = useState<PageId>('overview');
  const [language, setLanguage] = useState<Language>('en');
  const [districtId, setDistrictId] = useState<DistrictId>('dadu');
  const [routeMode, setRouteMode] = useState<RouteMode>('route2');
  const [layers, setLayers] = useState<Record<LayerKey, boolean>>({
    layerFlood: true,
    layerRoads: true,
    layerSettlements: true,
    layerDepots: true,
    layerWater: false,
  });

  const t = copy[language];
  const district = districts[districtId];

  const toggleLayer = (layer: LayerKey) => {
    setLayers((previousLayers) => ({ ...previousLayers, [layer]: !previousLayers[layer] }));
  };

  return (
    <main className="min-h-screen bg-[#eef4ef] text-[#17211d]">
      <AppHeader language={language} setLanguage={setLanguage} t={t} />
      <Navigation activePage={activePage} setActivePage={setActivePage} />

      <div className="mx-auto max-w-7xl px-4 py-4 sm:px-6">
        {activePage === 'overview' ? <OverviewPage onNavigate={setActivePage} /> : null}
        {activePage === 'early' ? <EarlyAssessmentPage /> : null}
        {activePage === 'detection' ? (
          <DetectionPage
            district={district}
            districtId={districtId}
            layers={layers}
            routeMode={routeMode}
            setDistrictId={setDistrictId}
            toggleLayer={toggleLayer}
            t={t}
          />
        ) : null}
        {activePage === 'alerts' ? <AlertsPage /> : null}
        {activePage === 'reports' ? <ReportsPage /> : null}
        {activePage === 'routing' ? (
          <RoutingPage
            district={district}
            layers={layers}
            routeMode={routeMode}
            setRouteMode={setRouteMode}
            t={t}
          />
        ) : null}
        {activePage === 'relief' ? <ReliefPage district={district} t={t} /> : null}
        {activePage === 'funding' ? <FundingPage /> : null}
      </div>
    </main>
  );
}
