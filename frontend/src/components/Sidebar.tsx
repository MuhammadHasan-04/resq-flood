import { districts, layerList } from '../data/prototypeData';
import type { Copy, DistrictId, LayerKey } from '../data/prototypeData';

type SidebarProps = {
  districtId: DistrictId;
  layers: Record<LayerKey, boolean>;
  setDistrictId: (districtId: DistrictId) => void;
  toggleLayer: (layer: LayerKey) => void;
  t: Copy;
};

export function Sidebar({ districtId, layers, setDistrictId, toggleLayer, t }: SidebarProps) {
  const alerts = Object.entries(districts) as [DistrictId, (typeof districts)[DistrictId]][];

  return (
    <aside className="space-y-4">
      <section className="panel">
        <div className="section-heading">
          <span>{t.alerts}</span>
          <span className="status-pill">{t.satellite}</span>
        </div>
        <div className="space-y-3">
          {alerts.map(([id, item]) => (
            <button
              key={id}
              className={`alert-card ${districtId === id ? 'alert-card-active' : ''}`}
              onClick={() => setDistrictId(id)}
            >
              <div>
                <div className="flex items-center gap-2">
                  <span className={`severity-dot severity-${item.severity.toLowerCase()}`} />
                  <span className="font-semibold">{item.name}</span>
                </div>
                <p className="mt-1 text-xs text-[#64766e]">{item.note}</p>
              </div>
              <div className="text-right">
                <div className="text-sm font-bold">{item.signal}%</div>
                <div className="text-[11px] uppercase text-[#6b7f76]">{item.severity}</div>
              </div>
            </button>
          ))}
        </div>
      </section>

      <section className="panel">
        <div className="section-heading">
          <span>Layers</span>
        </div>
        <div className="layer-list">
          {layerList.map((layer) => (
            <label key={layer} className="layer-row">
              <input type="checkbox" checked={layers[layer]} onChange={() => toggleLayer(layer)} />
              <span>{t[layer]}</span>
            </label>
          ))}
        </div>
      </section>
    </aside>
  );
}
