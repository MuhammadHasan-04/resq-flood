import { DetectionRunner } from '../components/DetectionRunner';
import { FloodMap } from '../components/FloodMap';
import { ImpactPanel } from '../components/ImpactPanel';
import { Sidebar } from '../components/Sidebar';
import { ValidationPanel } from '../components/ValidationPanel';
import { reliefCenters } from '../data/prototypeData';
import type { Copy, DistrictId, LayerKey, RouteMode } from '../data/prototypeData';

type DetectionPageProps = {
  district: {
    name: string;
    updated: string;
    severity: string;
    floodArea: string;
    affectedPeople: string;
    buildings: string;
    crops: string;
    roads: string;
    settlements: number;
    confidence: number;
  };
  districtId: DistrictId;
  layers: Record<LayerKey, boolean>;
  routeMode: RouteMode;
  setDistrictId: (districtId: DistrictId) => void;
  toggleLayer: (layer: LayerKey) => void;
  t: Copy;
};

export function DetectionPage({
  district,
  districtId,
  layers,
  routeMode,
  setDistrictId,
  toggleLayer,
  t,
}: DetectionPageProps) {
  return (
    <div className="two-column-page">
      <Sidebar
        districtId={districtId}
        layers={layers}
        setDistrictId={setDistrictId}
        toggleLayer={toggleLayer}
        t={t}
      />
      <section className="grid gap-4">
        <div className="page-title-row">
          <div>
            <h2>Flood Detection</h2>
            <p>Upload a Sentinel-1 radar image, run the trained model, and see the flood map with its evidence.</p>
          </div>
        </div>
        <DetectionRunner />
        <div className="grid gap-4 xl:grid-cols-[minmax(0,1.3fr)_360px]">
          <FloodMap district={district} layers={layers} routeMode={routeMode} t={t} />
          <ImpactPanel district={district} t={t} />
        </div>
        <section className="panel">
          <div className="section-heading">
            <span>Closest relief centers and district stores</span>
            <button className="small-action">Assign nearest center</button>
          </div>
          <div className="relief-center-list">
            {reliefCenters.map(([name, distance, status, stock]) => (
              <article key={name}>
                <strong>{name}</strong>
                <span>{distance}</span>
                <span className={`access ${status.toLowerCase()}`}>{status}</span>
                <p>{stock}</p>
              </article>
            ))}
          </div>
        </section>
        <ValidationPanel t={t} />
      </section>
    </div>
  );
}
