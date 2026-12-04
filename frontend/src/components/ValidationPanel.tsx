import type { Copy } from '../data/prototypeData';

export function ValidationPanel({ t }: { t: Copy }) {
  return (
    <section className="panel validation-panel">
      <div>
        <div className="section-heading">
          <span>{t.validation}</span>
        </div>
        <p>
          Demo indicators reserve space for the final validation harness. The current PoC shows
          the workflow; the full backend will compare flood masks with TU Wien references using
          CSI, IoU, precision, recall, and F1.
        </p>
      </div>
      <div className="quality-bars">
        <Quality label="Flood mask" value={78} />
        <Quality label="Road data" value={71} />
        <Quality label="Exposure data" value={83} />
      </div>
    </section>
  );
}

function Quality({ label, value }: { label: string; value: number }) {
  return (
    <div className="quality">
      <span>{label}</span>
      <div><i style={{ width: `${value}%` }} /></div>
      <strong>{value}%</strong>
    </div>
  );
}
