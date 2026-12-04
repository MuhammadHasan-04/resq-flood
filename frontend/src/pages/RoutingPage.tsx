import { SettlementRoutingPoc } from '../components/SettlementRoutingPoc';
import type { Copy, LayerKey, RouteMode } from '../data/prototypeData';

type RoutingPageProps = {
  district: {
    name: string;
    updated: string;
    severity: string;
  };
  layers: Record<LayerKey, boolean>;
  routeMode: RouteMode;
  setRouteMode: (routeMode: RouteMode) => void;
  t: Copy;
};

export function RoutingPage({ routeMode, setRouteMode }: RoutingPageProps) {
  return (
    <section className="page-grid">
      <div className="page-title-row">
        <div>
          <h2>Settlement-Level Flood Routing</h2>
          <p>Run the local backend to crop TU Wien flood evidence and compute OSM road routes for the Johi / Dadu pilot.</p>
        </div>
        <span className="status-pill strong">Backend required</span>
      </div>
      <SettlementRoutingPoc routeMode={routeMode} setRouteMode={setRouteMode} />
      <section className="panel workflow-panel">
        <button>Upload flood mask</button>
        <button>Select vulnerable settlement</button>
        <button>Snap to mapped road</button>
        <button>Apply routing</button>
      </section>
    </section>
  );
}
