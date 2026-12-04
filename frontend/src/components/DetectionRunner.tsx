import { useEffect, useMemo, useRef, useState } from 'react';
import { FloodResultMap, type RouteResult } from './FloodResultMap';

/* Live flood detection: uploads radar images to the ResQFlood detection service (U-Net + radar-threshold
   fallback) and shows the verdict, the measured areas, the maps and every note the detector produced. */

type Images = { overlay: string | null; radar: string | null; probability: string | null; threshold: string | null };

type DetectResult = {
  name: string;
  status: 'ok' | 'rejected' | 'error';
  message?: string;
  verdict?: string;
  verdict_level?: string;
  verdict_reason?: string;
  river_corridor_flood_km2?: number;
  result_id?: string;
  downloads?: Record<string, string>;
  flood?: boolean;
  mode?: string;
  polarisation?: string;
  flood_km2?: number;
  flood_pct?: number;
  confirmed_by_both_pct?: number;
  verdict_flood_km2?: number;
  possible_flood_pct?: number;
  permanent_water_km2?: number;
  unchanged_km2?: number | null;
  seasonal_water_km2?: number;
  permanent_water_source?: string;
  vv_threshold_db?: number;
  unet_thresholds?: { t_high: number; t_low: number } | null;
  valid_pct?: number;
  seconds?: number;
  notes?: string[];
  warnings?: number;
  fallback_only?: boolean;
  bounds?: [number, number, number, number] | null;
  size?: [number, number];
  images?: Images;
  truth?: { flood: boolean; flood_pct: number; verdict: string; matches: boolean; dataset: string };
  expected?: string;
  got?: string;
  passed?: boolean;
  what_it_shows?: string;
  input_type?: string;
  live?: LiveInfo;
};

type LiveInfo = {
  place: string;
  province: string;
  lat: number;
  lon: number;
  datetime: string;
  platform: string;
  relative_orbit: number;
  direction: string;
  source: 'rtc' | 'grd';
  age_hours: number;
  size_km: number;
  valid_pct: number;
  seconds: number;
  cached: boolean;
  item_ids: string[];
  before?: { datetime?: string; name?: string; message?: string | null; dates?: string[] } | null;
  optical?: { image?: string | null; datetime?: string; cloud_pct?: number; days_from_radar?: number; message?: string } | null;
};

type Place = { name: string; lon: number; lat: number; province: string };
type Pass = { datetime: string; platform: string; relative_orbit: number; direction: string; age_hours: number; cover: number };

type Preview = {
  name: string;
  status: 'ok' | 'rejected' | 'error';
  message?: string;
  note?: string;
  image?: string;
  size?: [number, number];
  polarisation?: string;
  bounds?: [number, number, number, number] | null;
};

type Health = { detector: string; model_loaded: boolean; device: string; error: string | null; demo_cases: number };
type DemoCase = { case: string; type: string; expected: string; what_it_shows: string };
type View = keyof Images;
type Step = { msg: string; t: number };

const LEVEL_CLASS: Record<string, string> = {
  'FLOOD DETECTED': 'is-flood',
  'SMALL FLOOD - CHECK': 'is-small',
  'RIVER IN HIGH FLOOD': 'is-river',
  'NO FLOOD DETECTED': 'is-clear',
};

const DOWNLOADS: [string, string][] = [
  ['flood_report.pdf', 'PDF report'],
  ['flood_classes.tif', 'Flood map GeoTIFF'],
  ['flood_areas.geojson', 'Flood areas GeoJSON'],
  ['flood_map.png', 'Flood map PNG'],
];

// Served by the detection service itself (one URL), or by the Vite dev server with the service on port 8000.
const API_BASE =
  (import.meta as unknown as { env: Record<string, string | undefined> }).env.VITE_DETECT_API ??
  (window.location.port === '5173' || window.location.port === '4173' ? 'http://127.0.0.1:8000' : '');

const VIEWS: [View, string][] = [
  ['overlay', 'Flood map'],
  ['probability', 'Model confidence'],
  ['threshold', 'Radar threshold'],
];

const LEGEND: [string, string][] = [
  ['#e11923', 'Flood'],
  ['#ffaa00', 'Possible flood (not counted)'],
  ['#1e5ae1', 'Permanent water'],
  ['#00c8d2', 'Seasonal water'],
  ['#96693c', 'Already dark in the dry season (not flood)'],
];

function fmt(value: number | undefined, digits = 1) {
  return value === undefined || value === null ? '–' : value.toLocaleString('en-US', { maximumFractionDigits: digits });
}

// Pass times come in UTC; Pakistan time is UTC+5.
function passTime(iso: string) {
  const t = new Date(iso);
  const pk = new Date(t.getTime() + 5 * 3600 * 1000);
  const two = (n: number) => String(n).padStart(2, '0');
  return `${pk.getUTCDate()} ${pk.toLocaleString('en-GB', { month: 'short', timeZone: 'UTC' })} ${pk.getUTCFullYear()}, ${two(pk.getUTCHours())}:${two(pk.getUTCMinutes())} PKT`;
}

function age(hours: number) {
  return hours < 48 ? `${Math.round(hours)} hours ago` : `${Math.round(hours / 24)} days ago`;
}

const SIZES: [number, string][] = [
  [10, '10 km × 10 km (about 15 s)'],
  [20, '20 km × 20 km (about 1 min)'],
  [40, '40 km × 40 km (about 4 min)'],
];

export function DetectionRunner() {
  const [health, setHealth] = useState<Health | null>(null);
  const [offline, setOffline] = useState(false);
  const [demos, setDemos] = useState<DemoCase[]>([]);
  const [files, setFiles] = useState<File[]>([]);
  const [refs, setRefs] = useState<File[]>([]);
  const [location, setLocation] = useState('');
  const [pixel, setPixel] = useState('20');
  const [demoCase, setDemoCase] = useState('');
  const [status, setStatus] = useState<'idle' | 'running' | 'done' | 'error'>('idle');
  const [error, setError] = useState('');
  const [results, setResults] = useState<DetectResult[]>([]);
  const [ignored, setIgnored] = useState<string[]>([]);
  const [active, setActive] = useState(0);
  const [view, setView] = useState<View>('overlay');
  const [previews, setPreviews] = useState<Preview[]>([]);
  const [previewing, setPreviewing] = useState(false);
  const fileInput = useRef<HTMLInputElement>(null);
  const refInput = useRef<HTMLInputElement>(null);
  const [mode, setMode] = useState<'upload' | 'live'>('upload');
  const [places, setPlaces] = useState<Place[]>([]);
  const [place, setPlace] = useState('Dadu');
  const [coords, setCoords] = useState('');
  const [sizeKm, setSizeKm] = useState(10);
  const [source, setSource] = useState<'rtc' | 'grd'>('rtc');
  const [passes, setPasses] = useState<Pass[]>([]);
  const [when, setWhen] = useState('');
  const [withBefore, setWithBefore] = useState(true);
  const [withOptical, setWithOptical] = useState(true);
  const [finding, setFinding] = useState(false);
  const [liveNote, setLiveNote] = useState('');
  const [untilDate, setUntilDate] = useState('');
  const [steps, setSteps] = useState<Step[]>([]);
  const [route, setRoute] = useState<RouteResult | null>(null);
  const [routing, setRouting] = useState<'idle' | 'running' | 'error'>('idle');
  const [routeError, setRouteError] = useState('');
  const [mapView, setMapView] = useState(true);
  const [picks, setPicks] = useState<{ lon: number; lat: number }[]>([]);

  const connect = async () => {
    try {
      const h = await fetch(`${API_BASE}/api/health`);
      if (!h.ok) throw new Error(String(h.status));
      setHealth((await h.json()) as Health);
      setOffline(false);
      const d = await fetch(`${API_BASE}/api/demo`);
      if (d.ok) setDemos((await d.json()) as DemoCase[]);
      const p = await fetch(`${API_BASE}/api/live/places`);
      if (p.ok) setPlaces((await p.json()) as Place[]);
    } catch {
      setHealth(null);
      setOffline(true);
    }
  };

  useEffect(() => {
    void connect();
  }, []);

  // Draw the chosen files straight away: a browser cannot display a radar GeoTIFF itself, so the service renders it.
  const chooseFiles = async (chosen: File[]) => {
    setFiles(chosen);
    setDemoCase('');
    setPreviews([]);
    setResults([]);
    setIgnored([]);
    setStatus('idle');
    setError('');
    if (!chosen.length) return;
    setPreviewing(true);
    const body = new FormData();
    chosen.forEach((f) => body.append('files', f));
    body.append('pixel_m', pixel);
    try {
      const response = await fetch(`${API_BASE}/api/preview`, { method: 'POST', body });
      if (response.ok) setPreviews(((await response.json()).previews as Preview[]) ?? []);
    } catch {
      setPreviews([]);
    } finally {
      setPreviewing(false);
    }
  };

  const needsLocation = useMemo(() => files.some((f) => /\.(png|jpe?g|bmp|webp)$/i.test(f.name)), [files]);
  const current = results[active];

  const finish = (list: DetectResult[], skipped: string[]) => {
    setRoute(null);
    setRouting('idle');
    setRouteError('');
    setPicks([]);
    setResults(list);
    setIgnored(skipped);
    setActive(0);
    setView('overlay');
    setStatus('done');
  };

  const fail = (reason: unknown) => {
    setStatus('error');
    setError(
      reason instanceof TypeError
        ? 'The detection service is not reachable. Start it, then press Detect again.'
        : String(reason instanceof Error ? reason.message : reason),
    );
  };

  const runUpload = async () => {
    if (!files.length) {
      setStatus('error');
      setError('Choose at least one radar image first.');
      return;
    }
    setStatus('running');
    setError('');
    const body = new FormData();
    files.forEach((f) => body.append('files', f));
    refs.forEach((f) => body.append('reference', f));
    body.append('location', location);
    body.append('pixel_m', pixel);
    try {
      const response = await fetch(`${API_BASE}/api/detect`, { method: 'POST', body });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.message ?? payload.detail ?? `Service returned ${response.status}`);
      finish(payload.results as DetectResult[], (payload.ignored as string[]) ?? []);
    } catch (reason) {
      fail(reason);
    }
  };

  const runDemo = async (name: string) => {
    if (!name) return;
    setStatus('running');
    setError('');
    try {
      const response = await fetch(`${API_BASE}/api/demo/${encodeURIComponent(name)}`, { method: 'POST' });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.detail ?? `Service returned ${response.status}`);
      finish([payload as DetectResult], []);
    } catch (reason) {
      fail(reason);
    }
  };

  // Live satellite data: a place from the list, or "lat, lon" typed by the user.
  const target = (): { place?: string; lat?: number; lon?: number } | null => {
    if (place !== '__coords') return { place };
    const m = coords.match(/(-?\d+(?:\.\d+)?)\s*[, ]\s*(-?\d+(?:\.\d+)?)/);
    return m ? { lat: Number(m[1]), lon: Number(m[2]) } : null;
  };

  const findPasses = async () => {
    const t = target();
    if (!t) {
      setLiveNote('Type the location as latitude, longitude, for example 26.73, 67.78.');
      return;
    }
    const p = t.place ? places.find((x) => x.name === t.place) : null;
    const lat = p ? p.lat : t.lat;
    const lon = p ? p.lon : t.lon;
    setFinding(true);
    setLiveNote('');
    try {
      const q = new URLSearchParams({ lat: String(lat), lon: String(lon), size_km: String(sizeKm), days: '45', source });
      if (untilDate) q.set('end', untilDate);
      const response = await fetch(`${API_BASE}/api/live/passes?${q}`);
      const payload = await response.json();
      const list = (payload.passes as Pass[]) ?? [];
      setPasses(list);
      setWhen(list[0]?.datetime ?? '');
      setLiveNote(list.length ? '' : payload.message ?? 'No satellite pass over this place in the last 45 days.');
    } catch (reason) {
      fail(reason);
    } finally {
      setFinding(false);
    }
  };

  const runLive = async () => {
    const t = target();
    if (!t) {
      setLiveNote('Type the location as latitude, longitude, for example 26.73, 67.78.');
      return;
    }
    setStatus('running');
    setError('');
    setSteps([]);
    try {
      const response = await fetch(`${API_BASE}/api/live/start`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...t, size_km: sizeKm, when: when || untilDate, source, before: withBefore, optical: withOptical, days: 45 }),
      });
      const started = await response.json();
      if (!response.ok) throw new Error(started.message ?? started.detail ?? `Service returned ${response.status}`);
      // the service works in the background; ask every second which step it is on
      for (;;) {
        await new Promise((r) => setTimeout(r, 1000));
        const j = await fetch(`${API_BASE}/api/live/job/${started.job}`);
        const job = await j.json();
        if (!j.ok) throw new Error(job.detail ?? `Service returned ${j.status}`);
        setSteps(job.steps as Step[]);
        if (job.done) {
          if (job.status !== 200) throw new Error(job.result?.message ?? `Service returned ${job.status}`);
          finish([job.result as DetectResult], []);
          return;
        }
      }
    } catch (reason) {
      fail(reason);
    }
  };

  const planRoutes = async () => {
    if (!current?.result_id) return;
    setRouting('running');
    setRouteError('');
    try {
      const response = await fetch(`${API_BASE}/api/route`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(
          picks.length === 2
            ? { result_id: current.result_id, start: [picks[0].lon, picks[0].lat], end: [picks[1].lon, picks[1].lat] }
            : { result_id: current.result_id },
        ),
      });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.message ?? payload.detail ?? `Service returned ${response.status}`);
      setRoute(payload as RouteResult);
      setMapView(true);
      setRouting('idle');
    } catch (reason) {
      setRouting('error');
      setRouteError(reason instanceof TypeError ? 'The service is not reachable.' : String(reason instanceof Error ? reason.message : reason));
    }
  };

  const reset = () => {
    setFiles([]);
    setRefs([]);
    setLocation('');
    setPreviews([]);
    setResults([]);
    setIgnored([]);
    setStatus('idle');
    setError('');
    if (fileInput.current) fileInput.current.value = '';
    if (refInput.current) refInput.current.value = '';
  };

  return (
    <section className="panel detect-runner" aria-label="Live flood detection">
      <div className="section-heading">
        <span>Live flood detection · Sentinel-1 radar</span>
        {health ? (
          <span className={`status-pill ${health.model_loaded ? '' : 'strong'}`}>
            {health.model_loaded ? `Model ready · ${health.device === 'cuda' ? 'GPU' : 'CPU'}` : 'Backup mode: radar threshold only'}
          </span>
        ) : (
          <span className="status-pill strong">{offline ? 'Detection service offline' : 'Connecting…'}</span>
        )}
      </div>

      {offline ? (
        <div className="detect-offline">
          <strong>The detection service is not running.</strong>
          <p>
            Start it from the ResQFlood folder, then reconnect:
            <code>uvicorn resqflood.api.detect_api:app --port 8000</code>
          </p>
          <button className="small-action" onClick={() => void connect()}>
            Reconnect
          </button>
        </div>
      ) : null}

      <div className="detect-mode" role="tablist" aria-label="Where the radar image comes from">
        <button role="tab" aria-selected={mode === 'upload'} className={mode === 'upload' ? 'active' : ''} onClick={() => setMode('upload')}>
          Upload an image
        </button>
        <button role="tab" aria-selected={mode === 'live'} className={mode === 'live' ? 'active' : ''} onClick={() => setMode('live')}>
          Fetch from the satellite (Sentinel-1, live)
        </button>
      </div>

      {mode === 'live' ? (
        <div className="detect-live">
          <div className="detect-form">
            <label className="detect-field">
              <span>Place in Pakistan</span>
              <select
                value={place}
                onChange={(e) => {
                  setPlace(e.target.value);
                  setPasses([]);
                  setWhen('');
                }}
              >
                {[...new Set(places.map((p) => p.province))].map((prov) => (
                  <optgroup key={prov} label={prov}>
                    {places
                      .filter((p) => p.province === prov)
                      .map((p) => (
                        <option key={p.name} value={p.name}>
                          {p.name}
                        </option>
                      ))}
                  </optgroup>
                ))}
                <option value="__coords">Other place: type latitude, longitude</option>
              </select>
              {place === '__coords' ? (
                <input type="text" value={coords} placeholder="26.73, 67.78" onChange={(e) => setCoords(e.target.value)} />
              ) : null}
            </label>

            <label className="detect-field">
              <span>Area around it</span>
              <select value={sizeKm} onChange={(e) => setSizeKm(Number(e.target.value))}>
                {SIZES.map(([km, label]) => (
                  <option key={km} value={km}>
                    {label}
                  </option>
                ))}
              </select>
              <small>Only this window is downloaded, not the whole satellite scene.</small>
            </label>

            <label className="detect-field">
              <span>Satellite product</span>
              <select
                value={source}
                onChange={(e) => {
                  setSource(e.target.value as 'rtc' | 'grd');
                  setPasses([]);
                  setWhen('');
                }}
              >
                <option value="rtc">Terrain corrected (the product the model learned from, 2 to 3 days old)</option>
                <option value="grd">Newest raw pass (a few hours old)</option>
              </select>
            </label>

            <div className="detect-field detect-checks">
              <label>
                <input type="checkbox" checked={withOptical} onChange={(e) => setWithOptical(e.target.checked)} /> Show an optical
                picture (Sentinel-2)
              </label>
              <label>
                <input type="checkbox" checked={withBefore} onChange={(e) => setWithBefore(e.target.checked)} /> Compare with the
                dry-season image (recommended: removes dry sand, bare soil and shadow)
              </label>
            </div>
          </div>

          <div className="detect-actions">
            <label className="detect-date">
              Passes up to
              <input
                type="date"
                value={untilDate}
                min="2015-01-01"
                onChange={(e) => {
                  setUntilDate(e.target.value);
                  setPasses([]);
                  setWhen('');
                }}
              />
              <small>{untilDate ? '' : '(today)'}</small>
            </label>
            <button className="small-action" disabled={finding || status === 'running' || offline} onClick={() => void findPasses()}>
              {finding ? 'Searching…' : 'Show satellite passes'}
            </button>
            {passes.length ? (
              <select value={when} onChange={(e) => setWhen(e.target.value)} aria-label="Satellite pass">
                {passes.map((p) => (
                  <option key={p.datetime} value={p.datetime}>
                    {passTime(p.datetime)} · {p.platform} · {p.direction} · {age(p.age_hours)}
                  </option>
                ))}
              </select>
            ) : (
              <span className="detect-or">or leave it: the newest pass is used</span>
            )}
            <button className="primary-action" disabled={status === 'running' || offline} onClick={() => void runLive()}>
              {status === 'running' ? 'Downloading and analysing…' : 'Fetch and detect'}
            </button>
          </div>
          {liveNote ? <p className="detect-error">{liveNote}</p> : null}
        </div>
      ) : (
        <>
      <label className="detect-field detect-upload">
        <span>Upload a radar image: the detector answers FLOOD or NO FLOOD</span>
        <input
          ref={fileInput}
          type="file"
          multiple
          accept=".tif,.tiff,.png,.jpg,.jpeg,.bmp,.webp,.zip,.pgw,.jgw,.wld,.txt"
          onChange={(e) => void chooseFiles(Array.from(e.target.files ?? []))}
        />
        <small>
          Any Sentinel-1 image, taken during a flood or in a dry month: GeoTIFF (for example a chip from a <b>sar</b>{' '}
          folder), Sentinel-1 GRD .zip, or PNG/JPG. Several files can be chosen at once.
        </small>
      </label>

      <details className="detect-advanced" open={needsLocation || undefined}>
        <summary>More options (only needed for PNG/JPG, or to compare with an earlier image)</summary>
        <div className="detect-form">
        <label className="detect-field">
          <span>Earlier image of the same place (optional)</span>
          <input
            ref={refInput}
            type="file"
            multiple
            accept=".tif,.tiff,.png,.jpg,.jpeg,.bmp,.webp"
            onChange={(e) => setRefs(Array.from(e.target.files ?? []))}
          />
          <small>Taken before the flood. Water already in it counts as normal water, not flood.</small>
        </label>

        <label className="detect-field">
          <span>Location {needsLocation ? '(needed for PNG/JPG)' : '(PNG/JPG only)'}</span>
          <input
            type="text"
            value={location}
            placeholder="west south east north   or   lat, lon"
            onChange={(e) => setLocation(e.target.value)}
          />
          <small>Example: 67.82446 26.64376 67.91662 26.73592. GeoTIFFs carry their own location.</small>
        </label>

        <label className="detect-field detect-field-narrow">
          <span>Pixel size (m)</span>
          <input type="number" min={2} max={500} value={pixel} onChange={(e) => setPixel(e.target.value)} />
          <small>Used with a centre point.</small>
        </label>
        </div>
      </details>

      {previewing ? <p className="detect-progress">Reading the uploaded image…</p> : null}
      {previews.length ? (
        <div className="detect-previews" aria-label="Uploaded images">
          {previews.map((p, i) => (
            <figure key={`${p.name}-${i}`} className={p.status === 'ok' ? '' : 'bad'}>
              {p.status === 'ok' && p.image ? <img src={p.image} alt={`Uploaded radar image ${p.name}`} /> : <div className="detect-noimage">Cannot be shown</div>}
              <figcaption>
                <strong>{p.name}</strong>
                {p.status === 'ok' ? (
                  <span>
                    {p.size?.[0]} × {p.size?.[1]} px · {p.polarisation} ·{' '}
                    {p.bounds ? 'location read from the file' : 'no location in the file: type it under More options'}
                    {p.note ? <em> {p.note}</em> : null}
                  </span>
                ) : (
                  <span>{p.message}</span>
                )}
              </figcaption>
            </figure>
          ))}
        </div>
      ) : null}

      <div className="detect-actions">
        <button className="primary-action" disabled={status === 'running' || offline} onClick={() => void runUpload()}>
          {status === 'running' ? 'Analysing…' : 'Detect floods'}
        </button>
        <button className="small-action" disabled={status === 'running'} onClick={reset}>
          Clear
        </button>
        <span className="detect-or">or run a test scene with a known answer</span>
        <select
          value={demoCase}
          disabled={status === 'running' || offline || !demos.length}
          onChange={(e) => {
            setDemoCase(e.target.value);
            void runDemo(e.target.value);
          }}
        >
          <option value="">{demos.length ? `Choose one of ${demos.length} test scenes` : 'No test scenes'}</option>
          {demos.map((d) => (
            <option key={d.case} value={d.case}>
              {d.case.replace(/_/g, ' ')} · {d.type}
            </option>
          ))}
        </select>
      </div>
        </>
      )}

      {status === 'running' && mode === 'live' ? (
        <ol className="detect-steps" aria-live="polite">
          {steps.length ? null : <li className="now">Starting…</li>}
          {steps.map((st, i) => (
            <li key={i} className={i === steps.length - 1 ? 'now' : 'done'}>
              {st.msg}
              <small>{i === steps.length - 1 ? 'working…' : `${fmt(steps[i + 1].t - st.t)} s`}</small>
            </li>
          ))}
        </ol>
      ) : null}
      {status === 'running' && mode !== 'live' ? (
        <p className="detect-progress">Reading the image, filtering speckle and running the model…</p>
      ) : null}
      {status === 'error' ? <p className="detect-error">{error}</p> : null}
      {ignored.length ? <p className="detect-ignored">Not analysed: {ignored.join(', ')}</p> : null}

      {results.length > 1 ? (
        <div className="detect-tabs" role="tablist">
          {results.map((r, i) => (
            <button key={`${r.name}-${i}`} role="tab" aria-selected={i === active} className={i === active ? 'active' : ''} onClick={() => setActive(i)}>
              <i className={r.status !== 'ok' ? 'dot-grey' : r.flood ? 'dot-red' : r.verdict_level === 'RIVER IN HIGH FLOOD' ? 'dot-blue' : 'dot-green'} />
              {r.name}
            </button>
          ))}
        </div>
      ) : null}

      {current && current.status !== 'ok' ? (
        <div className="detect-rejected">
          <strong>{current.status === 'rejected' ? `Not analysed: ${current.name}` : `Could not process ${current.name}`}</strong>
          <p>{current.message}</p>
          {current.expected ? <ExpectedLine result={current} /> : null}
        </div>
      ) : null}

      {current && current.status === 'ok' ? (
        <div className="detect-result">
          <div className="detect-map">
            <div className="detect-view-switch">
              {VIEWS.filter(([key]) => current.images?.[key]).map(([key, label]) => (
                <button key={key} className={view === key ? 'active' : ''} onClick={() => setView(key)}>
                  {label}
                </button>
              ))}
            </div>
            {current.bounds && current.images?.overlay ? (
              <div className="detect-view-switch detect-map-toggle">
                <button className={mapView ? 'active' : ''} onClick={() => setMapView(true)}>
                  On the map
                </button>
                <button className={!mapView ? 'active' : ''} onClick={() => setMapView(false)}>
                  Side by side
                </button>
              </div>
            ) : null}
            {mapView && current.bounds && current.images?.overlay ? (
              <FloodResultMap
                bounds={current.bounds}
                overlay={current.images[view] ?? current.images.overlay}
                route={route}
                picks={picks}
                onPick={
                  current.result_id
                    ? (p) => {
                        setRoute(null);
                        setPicks((old) => (old.length >= 2 ? [p] : [...old, p]));
                      }
                    : undefined
                }
              />
            ) : null}
            <div className="detect-pair">
              <figure>
                <img src={current.images?.radar ?? ''} alt={`Radar image ${current.name}`} />
                <figcaption>
                  {current.live
                    ? `Sentinel-1 radar, ${passTime(current.live.datetime)} (speckle filtered)`
                    : 'Uploaded image (radar, speckle filtered)'}
                </figcaption>
              </figure>
              <figure>
                <img src={current.images?.[view] ?? current.images?.overlay ?? ''} alt={`${view} of ${current.name}`} />
                <figcaption>{VIEWS.find(([key]) => key === view)?.[1] ?? 'Flood map'}</figcaption>
              </figure>
              {current.live?.optical?.image ? (
                <figure>
                  <img src={current.live.optical.image} alt="Sentinel-2 optical picture of the same area" />
                  <figcaption>
                    Optical picture, Sentinel-2, {current.live.optical.datetime?.slice(0, 10)} ({fmt(current.live.optical.days_from_radar)}{' '}
                    days from the radar pass, {fmt(current.live.optical.cloud_pct)}% cloud). Only for the eye: the detector uses radar.
                  </figcaption>
                </figure>
              ) : null}
            </div>
            <div className="detect-legend">
              {LEGEND.map(([colour, label]) => (
                <span key={label}>
                  <i style={{ background: colour }} />
                  {label}
                </span>
              ))}
            </div>
            {current.bounds ? (
              <p className="detect-bounds">
                W {current.bounds[0].toFixed(4)} · S {current.bounds[1].toFixed(4)} · E {current.bounds[2].toFixed(4)} · N{' '}
                {current.bounds[3].toFixed(4)}
              </p>
            ) : (
              <p className="detect-bounds">No location: permanent water could not be looked up.</p>
            )}
          </div>

          <div className="detect-summary">
            <div className={`detect-verdict ${LEVEL_CLASS[current.verdict_level ?? ''] ?? (current.flood ? 'is-flood' : 'is-clear')}`}>
              <span>{current.name}</span>
              <strong>{current.verdict_level ?? current.verdict}</strong>
              {current.verdict_reason ? <em>{current.verdict_reason}</em> : null}
              <small>
                {current.fallback_only ? 'Backup mode (radar threshold only): confirm with a second source' : current.mode} ·{' '}
                {fmt(current.seconds)} s
              </small>
            </div>
            {current.expected ? <ExpectedLine result={current} /> : null}
            {current.truth ? (
              <p className={`detect-expected ${current.truth.matches ? 'pass' : 'fail'}`}>
                Known answer for this chip (its label file): {current.truth.verdict}, {current.truth.flood_pct}% flood.{' '}
                <span>The detector is {current.truth.matches ? 'correct' : 'wrong'} here.</span>
              </p>
            ) : null}

            <div className="metric-grid">
              <div className="metric">
                <span>Flooded area</span>
                <strong>{fmt(current.flood_km2, 2)} km²</strong>
              </div>
              <div className="metric">
                <span>Share of the image</span>
                <strong>{fmt(current.flood_pct)}%</strong>
              </div>
              <div className="metric">
                <span>Confirmed by both methods</span>
                <strong>{fmt(current.confirmed_by_both_pct)}%</strong>
              </div>
              <div className="metric">
                <span>Permanent water (not flood)</span>
                <strong>{fmt(current.permanent_water_km2, 2)} km²</strong>
              </div>
            </div>

            {current.downloads ? (
              <div className="detect-downloads">
                <span>Download</span>
                {DOWNLOADS.filter(([f]) => current.downloads?.[f]).map(([f, label]) => (
                  <a key={f} className="small-action" href={`${API_BASE}${current.downloads?.[f]}`} download>
                    {label}
                  </a>
                ))}
              </div>
            ) : null}

            {current.bounds && current.result_id ? (
              <div className="detect-routing">
                <button className="primary-action" disabled={routing === 'running'} onClick={() => void planRoutes()}>
                  {routing === 'running' ? 'Reading roads and planning…' : route ? 'Plan again' : 'Plan relief routes on this flood map'}
                </button>
                <small>
                  OpenStreetMap roads in this window, scored against the detected flood (flood-aware routing).{' '}
                  {picks.length === 2
                    ? 'Start and end chosen on the map.'
                    : picks.length === 1
                      ? 'Start chosen: click the map again for the end.'
                      : 'Click the map to choose a start and an end, or leave it to route between the two main settlements.'}
                </small>
                {routing === 'error' ? <p className="detect-error">{routeError}</p> : null}
                {route ? (
                  <>
                    <table className="detect-route-table">
                      <thead>
                        <tr>
                          <th>
                            Route ({route.start.name} → {route.end.name})
                          </th>
                          <th>Length</th>
                          <th>Under water</th>
                        </tr>
                      </thead>
                      <tbody>
                        {route.routes.map((r) => (
                          <tr key={r.id} className={r.id === route.preferred ? 'best' : ''}>
                            <td>
                              {r.label}
                              {r.id === route.preferred ? ' · recommended' : ''}
                            </td>
                            <td>{fmt(r.stats.length_km, 2)} km</td>
                            <td>{fmt(r.stats.flood_exposed_km, 2)} km</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                    <p className="detect-route-facts">
                      {route.evidence.roads_in_window} road segments ({fmt(route.evidence.road_km)} km) in the window ·{' '}
                      {route.evidence.flooded_roads} flooded (30 % or more under water) · about {fmt(route.evidence.flooded_road_km)} km
                      of road under water · {route.evidence.flooded_bridges} flooded bridges · {fmt(route.seconds)} s
                      {route.routes.length > 1 &&
                      route.routes[0].stats.length_km === route.routes[1].stats.length_km &&
                      route.routes[0].stats.flood_exposed_km === route.routes[1].stats.flood_exposed_km
                        ? ' · no road avoids the flood here, so both routes are the same'
                        : ''}
                    </p>
                  </>
                ) : null}
              </div>
            ) : null}

            {current.live ? (
              <dl className="detect-facts detect-live-facts">
                <dt>Place</dt>
                <dd>
                  {current.live.place}
                  {current.live.province ? `, ${current.live.province}` : ''} · {current.live.size_km} km window
                </dd>
                <dt>Satellite pass</dt>
                <dd>
                  {current.live.platform} · {passTime(current.live.datetime)} · {age(current.live.age_hours)} ·{' '}
                  {current.live.direction} orbit {current.live.relative_orbit}
                </dd>
                <dt>Product</dt>
                <dd>
                  {current.live.source === 'rtc' ? 'Sentinel-1 RTC (terrain corrected)' : 'Sentinel-1 GRD (raw, calibrated here)'} ·
                  Microsoft Planetary Computer · {current.live.cached ? 'saved copy, no download' : `downloaded in ${fmt(current.live.seconds)} s`}
                </dd>
                {current.live.before ? (
                  <>
                    <dt>Dry-season image</dt>
                    <dd>
                      {current.live.before.dates && current.live.before.dates.length > 1
                        ? `median of ${current.live.before.dates.length} passes: ${current.live.before.dates.map((d) => d.slice(0, 10)).join(', ')}`
                        : current.live.before.datetime
                          ? passTime(current.live.before.datetime)
                          : current.live.before.message}
                    </dd>
                  </>
                ) : null}
                {current.live.optical && !current.live.optical.image ? (
                  <>
                    <dt>Optical picture</dt>
                    <dd>{current.live.optical.message}</dd>
                  </>
                ) : null}
              </dl>
            ) : null}

            <dl className="detect-facts">
              <dt>Counted for the verdict</dt>
              <dd>{fmt(current.verdict_flood_km2, 2)} km² outside rivers, banks and specks</dd>
              {current.river_corridor_flood_km2 ? (
                <>
                  <dt>Inside the river corridor</dt>
                  <dd>{fmt(current.river_corridor_flood_km2, 2)} km² of water where the river spreads in normal monsoons (not counted)</dd>
                </>
              ) : null}
              {current.unchanged_km2 ? (
                <>
                  <dt>Already dark in the dry season</dt>
                  <dd>{fmt(current.unchanged_km2, 2)} km² of water-looking ground (pond, dry sand, bare soil or shadow) not counted as flood</dd>
                </>
              ) : null}
              <dt>Permanent water from</dt>
              <dd>{current.permanent_water_source}</dd>
              <dt>Input</dt>
              <dd>
                {current.polarisation} · {current.size?.[0]} × {current.size?.[1]} px · {fmt(current.valid_pct)}% valid
              </dd>
              <dt>Thresholds</dt>
              <dd>
                radar {fmt(current.vv_threshold_db)} dB
                {current.unet_thresholds ? ` · model ${current.unet_thresholds.t_high} / ${current.unet_thresholds.t_low}` : ''}
              </dd>
            </dl>

            {current.notes?.length ? (
              <ul className="detect-notes">
                {current.notes.map((note, i) => (
                  <li key={i} className={/^warning/i.test(note) ? 'warn' : ''}>
                    {note}
                  </li>
                ))}
              </ul>
            ) : null}
          </div>
        </div>
      ) : null}
    </section>
  );
}

function ExpectedLine({ result }: { result: DetectResult }) {
  return (
    <p className={`detect-expected ${result.passed ? 'pass' : 'fail'}`}>
      {result.passed ? 'Matches' : 'Differs from'} the expected answer ({result.expected}).{' '}
      {result.what_it_shows ? <span>{result.what_it_shows}</span> : null}
    </p>
  );
}
