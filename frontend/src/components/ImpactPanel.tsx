import type { Copy } from '../data/prototypeData';

type ImpactPanelProps = {
  district: {
    floodArea: string;
    affectedPeople: string;
    buildings: string;
    crops: string;
    roads: string;
    settlements: number;
    confidence: number;
  };
  t: Copy;
};

export function ImpactPanel({ district, t }: ImpactPanelProps) {
  return (
    <section className="panel">
      <div className="section-heading">
        <span>{t.impact}</span>
        <span className="status-pill">{t.confidence} {district.confidence}%</span>
      </div>
      <div className="metric-grid">
        <Metric label={t.floodArea} value={district.floodArea} />
        <Metric label={t.affectedPeople} value={district.affectedPeople} />
        <Metric label={t.buildings} value={district.buildings} />
        <Metric label={t.crops} value={district.crops} />
        <Metric label={t.roads} value={district.roads} />
        <Metric label={t.settlements} value={String(district.settlements)} />
      </div>
    </section>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="metric">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}
