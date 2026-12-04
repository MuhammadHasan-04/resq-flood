import { useMemo, useState } from 'react';
import type { RouteMode } from '../data/prototypeData';

type MapPoint = {
  x: number;
  y: number;
  lon: number;
  lat: number;
};

type BackendRoute = {
  id: RouteMode;
  label: string;
  stats: {
    length_km: number;
    flood_exposed_km: number;
    mean_flood_score: number;
    edge_count: number;
  };
  points: MapPoint[];
};

type BackendRouteResult = {
  pilot: string;
  bbox: [number, number, number, number];
  start: MapPoint;
  end: MapPoint;
  preferredRouteId: RouteMode;
  evidence: {
    road_segments_in_bbox: number;
    settlement_points_in_bbox: number;
    graph_nodes: number;
    graph_edges: number;
    roads_with_flood_overlap_gt_5pct: number;
    start_snap_m: number;
    end_snap_m: number;
  };
  routes: BackendRoute[];
  floodImage: string;
};

type SettlementRoutingPocProps = {
  routeMode: RouteMode;
  setRouteMode: (routeMode: RouteMode) => void;
};

const API_URL = 'http://127.0.0.1:8001/api/route';

const routeColors: Record<RouteMode, string> = {
  route1: '#b33424',
  route2: '#047857',
  route3: '#7c2d12',
};

function pointsToPolyline(points: MapPoint[]) {
  return points.map((point) => `${point.x},${point.y}`).join(' ');
}

function routeStatus(route: BackendRoute, preferredRouteId: RouteMode) {
  if (route.id === preferredRouteId) return 'Recommended';
  if (route.stats.flood_exposed_km > 5) return 'Risky';
  return 'Backup';
}

export function SettlementRoutingPoc({ routeMode, setRouteMode }: SettlementRoutingPocProps) {
  const [result, setResult] = useState<BackendRouteResult | null>(null);
  const [status, setStatus] = useState<'idle' | 'running' | 'done' | 'error'>('idle');
  const [error, setError] = useState('');

  const selectedRoute = useMemo(() => {
    if (!result) return null;
    return result.routes.find((route) => route.id === routeMode) ?? result.routes[0];
  }, [result, routeMode]);

  const preferredRoute = useMemo(() => {
    if (!result) return null;
    return result.routes.find((route) => route.id === result.preferredRouteId) ?? result.routes[0];
  }, [result]);

  const runRouting = async () => {
    setStatus('running');
    setError('');
    try {
      const response = await fetch(API_URL, { method: 'POST' });
      if (!response.ok) {
        throw new Error(`Backend returned ${response.status}`);
      }
      const payload = (await response.json()) as BackendRouteResult;
      setResult(payload);
      setRouteMode(payload.preferredRouteId);
      setStatus('done');
    } catch (caught) {
      setStatus('error');
      setError(caught instanceof Error ? caught.message : 'Routing backend is not reachable');
    }
  };

  return (
    <section className="settlement-routing-shell">
      <div className="panel settlement-routing-summary">
        <div>
          <span className="eyebrow">Live backend routing</span>
          <h3>{result?.pilot ?? 'Johi / Dadu settlement pilot'}</h3>
          <p>
            Click Apply routing to call the Python backend. It crops the TU Wien flood raster,
            loads OSM roads, builds the road graph, computes routes, and returns actual route geometry.
          </p>
        </div>
        <div className="routing-proof-grid">
          <div>
            <span>Road segments</span>
            <strong>{result ? result.evidence.road_segments_in_bbox.toLocaleString() : '-'}</strong>
          </div>
          <div>
            <span>Settlement points</span>
            <strong>{result ? result.evidence.settlement_points_in_bbox.toLocaleString() : '-'}</strong>
          </div>
          <div>
            <span>Flood-overlap roads</span>
            <strong>{result ? result.evidence.roads_with_flood_overlap_gt_5pct.toLocaleString() : '-'}</strong>
          </div>
          <div>
            <span>Route options</span>
            <strong>{result ? result.routes.length : '-'}</strong>
          </div>
        </div>
      </div>

      <div className="grid gap-4 xl:grid-cols-[minmax(0,1.35fr)_390px]">
        <div className="panel settlement-routing-map-card">
          <div className="section-heading">
            <span>Actual TU Wien flood raster crop with computed route overlay</span>
            <span className={status === 'done' ? 'status-pill strong' : 'status-pill'}>
              {status === 'running' ? 'Running backend' : status === 'done' ? 'Backend result' : 'Waiting'}
            </span>
          </div>

          <div className="live-routing-map">
            {result ? (
              <>
                <img src={result.floodImage} alt="TU Wien flood raster crop" />
                <svg viewBox="0 0 100 100" role="img" aria-label="Computed route overlay">
                  {result.routes.map((route) => (
                    <polyline
                      key={route.id}
                      points={pointsToPolyline(route.points)}
                      fill="none"
                      stroke={routeColors[route.id]}
                      strokeWidth={route.id === selectedRoute?.id ? 1.45 : 0.8}
                      strokeOpacity={route.id === selectedRoute?.id ? 0.98 : 0.42}
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />
                  ))}
                  <circle cx={result.start.x} cy={result.start.y} r="1.35" fill="#01411c" stroke="#ffffff" strokeWidth="0.55" />
                  <circle cx={result.end.x} cy={result.end.y} r="1.35" fill="#b33424" stroke="#ffffff" strokeWidth="0.55" />
                </svg>
              </>
            ) : (
              <div className="routing-placeholder">
                <strong>TU Wien flood raster will appear here</strong>
                <span>Start the backend, then click Apply routing.</span>
              </div>
            )}
          </div>

          <div className="route-map-legend">
            <span><i className="legend-risky" /> shortest / risky route</span>
            <span><i className="legend-preferred" /> recommended lower-exposure route</span>
            <span><i className="legend-open" /> alternate route</span>
            <span><i className="legend-settlement" /> start and settlement points</span>
          </div>
        </div>

        <aside className="panel settlement-route-control">
          <div className="section-heading">
            <span>Backend control</span>
            <span className="status-pill">{status}</span>
          </div>
          <button className="primary-action route-run-button" onClick={runRouting} disabled={status === 'running'}>
            {status === 'running' ? 'Running route engine...' : 'Apply routing'}
          </button>
          {status === 'error' ? (
            <div className="route-error">
              <strong>Backend not running</strong>
              <span>{error}</span>
              <small>Start it with: python backend/server.py</small>
            </div>
          ) : null}

          {result && selectedRoute && preferredRoute ? (
            <>
              <div className="segmented">
                {result.routes.map((route) => (
                  <button
                    key={route.id}
                    className={routeMode === route.id ? 'selected' : ''}
                    onClick={() => setRouteMode(route.id)}
                  >
                    {route.id}
                  </button>
                ))}
              </div>
              <div className="route-summary">
                <div><span>Distance</span><strong>{selectedRoute.stats.length_km} km</strong></div>
                <div><span>Flood overlap</span><strong>{selectedRoute.stats.flood_exposed_km} km</strong></div>
                <div><span>Status</span><strong>{routeStatus(selectedRoute, result.preferredRouteId)}</strong></div>
              </div>
              <p className="route-note">
                {selectedRoute.label}. The backend chooses the route with lower flood-exposed length,
                not simply the shortest road path.
              </p>
              <div className="route-decision-box">
                <span>Recommended choice</span>
                <strong>{preferredRoute.id}: {preferredRoute.label}</strong>
                <p>
                  {preferredRoute.stats.length_km} km total, {preferredRoute.stats.flood_exposed_km} km flood-exposed.
                  This result was computed by the Python backend from the TU Wien raster and OSM roads.
                </p>
              </div>
              <div className="route-table-mini">
                {result.routes.map((route) => (
                  <button
                    key={route.id}
                    className={route.id === result.preferredRouteId ? 'preferred' : ''}
                    onClick={() => setRouteMode(route.id)}
                  >
                    <span>{route.id}: {route.label}</span>
                    <strong>{route.stats.flood_exposed_km} km exposed</strong>
                  </button>
                ))}
              </div>
            </>
          ) : (
            <p className="route-note">
              This page is waiting for a backend result. It will not show route lines until the Python routing engine finishes.
            </p>
          )}
        </aside>
      </div>
    </section>
  );
}
