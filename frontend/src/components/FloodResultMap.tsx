import { useEffect, useMemo, useRef, useState } from 'react';

/* The flood map on a real map: OpenStreetMap tiles (fetched by the browser; without internet only the flood map is
   drawn), the detector's flood map on top, and - after "Plan relief routes" - the flooded roads and the routes. */

type LonLat = { lon: number; lat: number };
export type RouteResult = {
  bbox: [number, number, number, number];
  start: LonLat & { name: string };
  end: LonLat & { name: string };
  preferred: string;
  routes: { id: string; label: string; stats: { length_km: number; flood_exposed_km: number; edge_count: number }; points: LonLat[] }[];
  flooded_roads: { name: string; cls: string; bridge: string; frac: number; points: [number, number][] }[];
  evidence: {
    roads_in_window: number;
    road_km: number;
    flooded_roads: number;
    flooded_road_km: number;
    flooded_bridges: number;
    start_snap_m: number;
    end_snap_m: number;
  };
  places: { name: string; cls: string; lon: number; lat: number }[];
  seconds: number;
};

const TILE = 256;
const ROUTE_COLOURS: Record<string, string> = { route1: '#7c2d12', route2: '#047857' };

// Web Mercator: lon/lat -> world pixel at zoom z
function lonlat(x: number, y: number, z: number) {
  const s = TILE * 2 ** z;
  return { lon: (x / s) * 360 - 180, lat: (Math.atan(Math.sinh(Math.PI * (1 - (2 * y) / s))) * 180) / Math.PI };
}

function world(lon: number, lat: number, z: number) {
  const s = TILE * 2 ** z;
  const x = ((lon + 180) / 360) * s;
  const r = (lat * Math.PI) / 180;
  const y = ((1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2) * s;
  return { x, y };
}

export function FloodResultMap({
  bounds,
  overlay,
  route,
  width = 640,
  picks = [],
  onPick,
}: {
  bounds: [number, number, number, number];
  overlay: string;
  route?: RouteResult | null;
  width?: number;
  picks?: LonLat[];
  onPick?: (p: LonLat) => void;
}) {
  const [box, setBox] = useState(0);
  const holder = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = holder.current;
    if (!el) return;
    const ro = new ResizeObserver(() => setBox(el.clientWidth));
    ro.observe(el);
    setBox(el.clientWidth);
    return () => ro.disconnect();
  }, []);
  const [opacity, setOpacity] = useState(0.7);
  const [base, setBase] = useState(true);
  const [tileErrors, setTileErrors] = useState(0);
  const [w, s, e, n] = bounds;
  // a margin of 15 % around the image, so the surroundings are visible
  const mx = (e - w) * 0.15;
  const my = (n - s) * 0.15;
  const view = useMemo(() => {
    let z = 18;
    for (; z > 3; z--) {
      const a = world(w - mx, n + my, z);
      const b = world(e + mx, s - my, z);
      if (b.x - a.x <= width) break;
    }
    const a = world(w - mx, n + my, z);
    const b = world(e + mx, s - my, z);
    const tiles: { x: number; y: number; key: string }[] = [];
    for (let tx = Math.floor(a.x / TILE); tx <= Math.floor(b.x / TILE); tx++)
      for (let ty = Math.floor(a.y / TILE); ty <= Math.floor(b.y / TILE); ty++) tiles.push({ x: tx, y: ty, key: `${z}/${tx}/${ty}` });
    return { z, ox: a.x, oy: a.y, w: b.x - a.x, h: b.y - a.y, tiles };
  }, [w, s, e, n, mx, my, width]);
  const px = (lon: number, lat: number) => {
    const p = world(lon, lat, view.z);
    return { x: p.x - view.ox, y: p.y - view.oy };
  };
  const tl = px(w, n);
  const br = px(e, s);
  const line = (pts: LonLat[] | [number, number][]) =>
    pts
      .map((p) => {
        const q = Array.isArray(p) ? px(p[0], p[1]) : px(p.lon, p.lat);
        return `${q.x.toFixed(1)},${q.y.toFixed(1)}`;
      })
      .join(' ');

  return (
    <figure className="flood-map" ref={holder}>
      {/* drawn at a whole zoom level, then scaled to the width of the column */}
      <div className="flood-map-frame" style={{ height: view.h * (box ? box / view.w : 1) }}>
      <div
        className={`flood-map-canvas${onPick ? ' can-pick' : ''}`}
        style={{ width: view.w, height: view.h, transform: box ? `scale(${box / view.w})` : undefined, transformOrigin: '0 0' }}
        onClick={(ev) => {
          if (!onPick) return;
          const r = ev.currentTarget.getBoundingClientRect();
          const k = r.width / view.w;
          onPick(lonlat((ev.clientX - r.left) / k + view.ox, (ev.clientY - r.top) / k + view.oy, view.z));
        }}
      >
        {base
          ? view.tiles.map((t) => (
              <img
                key={t.key}
                className="flood-map-tile"
                src={`https://tile.openstreetmap.org/${t.key}.png`}
                alt=""
                loading="lazy"
                referrerPolicy="no-referrer"
                onError={() => setTileErrors((k) => k + 1)}
                style={{ left: t.x * TILE - view.ox, top: t.y * TILE - view.oy }}
              />
            ))
          : null}
        <img
          className="flood-map-overlay"
          src={overlay}
          alt="Flood map on the base map"
          style={{ left: tl.x, top: tl.y, width: br.x - tl.x, height: br.y - tl.y, opacity }}
        />
        <svg className="flood-map-svg" width={view.w} height={view.h} viewBox={`0 0 ${view.w} ${view.h}`}>
          <rect x={tl.x} y={tl.y} width={br.x - tl.x} height={br.y - tl.y} fill="none" stroke="#0f2a3c" strokeDasharray="5 4" />
          {route?.flooded_roads.map((r, i) => (
            <polyline key={`f${i}`} points={line(r.points)} fill="none" stroke="#111" strokeWidth={r.bridge === 'T' ? 4 : 2.5} strokeOpacity={0.8} />
          ))}
          {route?.routes.map((r) => (
            <polyline
              key={r.id}
              points={line(r.points)}
              fill="none"
              stroke={ROUTE_COLOURS[r.id] ?? '#334'}
              strokeWidth={r.id === route.preferred ? 5 : 3.5}
              strokeDasharray={r.id === route.preferred ? undefined : '8 5'}
              strokeLinecap="round"
            />
          ))}
          {!route
            ? picks.map((p, i) => {
                const q = px(p.lon, p.lat);
                return (
                  <g key={`p${i}`}>
                    <circle cx={q.x} cy={q.y} r={7} fill={i ? '#b91c1c' : '#1d4ed8'} stroke="#fff" strokeWidth={2} />
                    <text x={q.x + 10} y={q.y - 8} className="flood-map-label">
                      {i ? 'End' : 'Start'}
                    </text>
                  </g>
                );
              })
            : null}
          {route
            ? [route.start, route.end].map((p, i) => {
                const q = px(p.lon, p.lat);
                return (
                  <g key={i}>
                    <circle cx={q.x} cy={q.y} r={7} fill={i ? '#b91c1c' : '#1d4ed8'} stroke="#fff" strokeWidth={2} />
                    <text x={q.x + 10} y={q.y - 8} className="flood-map-label">
                      {i ? 'End: ' : 'Start: '}
                      {p.name}
                    </text>
                  </g>
                );
              })
            : null}
        </svg>
      </div>
        {base ? <span className="flood-map-credit">© OpenStreetMap contributors</span> : null}
      </div>
      <figcaption className="flood-map-controls">
        <label>
          Flood map opacity
          <input type="range" min={0} max={1} step={0.05} value={opacity} onChange={(ev) => setOpacity(Number(ev.target.value))} />
        </label>
        <label>
          <input type="checkbox" checked={base} onChange={(ev) => setBase(ev.target.checked)} /> Base map (OpenStreetMap)
        </label>
        {base && tileErrors > 0 ? <small>Base map not loaded (no internet?): the flood map is still correct.</small> : null}
        {route ? (
          <span className="flood-map-key">
            <i style={{ background: ROUTE_COLOURS.route2 }} /> flood-aware route <i style={{ background: ROUTE_COLOURS.route1 }} /> shortest route{' '}
            <i style={{ background: '#111' }} /> flooded road
          </span>
        ) : null}
      </figcaption>
    </figure>
  );
}
