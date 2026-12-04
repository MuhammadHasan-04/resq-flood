import type { Copy, LayerKey, RouteMode } from '../data/prototypeData';

type FloodMapProps = {
  district: {
    name: string;
    updated: string;
    severity: string;
  };
  layers: Record<LayerKey, boolean>;
  routeMode: RouteMode;
  t: Copy;
};

export function FloodMap({ district, layers, routeMode, t }: FloodMapProps) {
  return (
    <section className="map-panel">
      <div className="map-toolbar">
        <div>
          <h2>{district.name} assessment</h2>
          <p>{district.updated} | Sentinel-1 SAR demo scene</p>
        </div>
        <span className="status-pill strong">{district.severity}</span>
      </div>
      <div className="demo-map" aria-label="Interactive demo flood map">
        <img
          className="real-flood-map"
          src="/assets/pakistan-sentinel1-flood-2022.jpeg"
          alt="Copernicus Sentinel-1 radar image showing flood extent in southern Pakistan"
        />
        {layers.layerWater && <span className="permanent-water-line river-line-a" />}
        {layers.layerWater && <span className="permanent-water-line river-line-b" />}
        {layers.layerRoads && <span className="road road-main" />}
        {layers.layerRoads && <span className="road road-risky" />}
        {layers.layerRoads && <span className="road road-blocked" />}
        {layers.layerDepots && <span className="depot depot-a">RC</span>}
        {layers.layerDepots && <span className="depot depot-b">DS</span>}
        {layers.layerSettlements && <span className="settlement settlement-a" />}
        {layers.layerSettlements && <span className="settlement settlement-b" />}
        {layers.layerSettlements && <span className="settlement settlement-c" />}
        <span className={`route-line route-${routeMode}`} />
      </div>
    </section>
  );
}
