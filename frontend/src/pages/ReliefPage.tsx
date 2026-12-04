import { ImpactPanel } from '../components/ImpactPanel';
import { ReliefTable } from '../components/ReliefTable';
import type { Copy } from '../data/prototypeData';

type ReliefPageProps = {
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

export function ReliefPage({ district, t }: ReliefPageProps) {
  return (
    <section className="page-grid">
      <div className="page-title-row">
        <div>
          <h2>Relief Allocation and Demand Estimation</h2>
          <p>Convert impact numbers into estimated food, shelter, medicine, and transport needs.</p>
        </div>
        <button className="primary-action">Optimize allocation plan</button>
      </div>
      <div className="grid gap-4 xl:grid-cols-[360px_minmax(0,1fr)]">
        <ImpactPanel district={district} t={t} />
        <ReliefTable t={t} />
      </div>
      <section className="panel workflow-panel">
        <button>Estimate food packs</button>
        <button>Estimate shelter kits</button>
        <button>Assign camp sites</button>
        <button>Generate supply trips</button>
      </section>
    </section>
  );
}
