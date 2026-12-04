import { routeData } from '../data/prototypeData';
import type { Copy, RouteMode } from '../data/prototypeData';

type RoutingPanelProps = {
  routeMode: RouteMode;
  setRouteMode: (routeMode: RouteMode) => void;
  t: Copy;
};

export function RoutingPanel({ routeMode, setRouteMode, t }: RoutingPanelProps) {
  const route = routeData[routeMode];

  return (
    <section className="panel">
      <div className="section-heading">
        <span>{t.routing}</span>
      </div>
      <div className="segmented">
        {(['route1', 'route2', 'route3'] as RouteMode[]).map((mode) => (
          <button
            key={mode}
            className={routeMode === mode ? 'selected' : ''}
            onClick={() => setRouteMode(mode)}
          >
            {t[mode]}
          </button>
        ))}
      </div>
      <div className="route-summary">
        <div><span>Distance</span><strong>{route.distance}</strong></div>
        <div><span>Time</span><strong>{route.time}</strong></div>
        <div><span>Status</span><strong>{route.risk}</strong></div>
      </div>
      <p className="route-note">{route.description}</p>
      <div className="access-list">
        <span className="access open">{t.safe}: 1 route</span>
        <span className="access risky">{t.risky}: 2 routes</span>
      </div>
    </section>
  );
}
