import { earlyRiskFactors, earlyRoadRisks, earlySettlementRisks } from '../data/prototypeData';

const roadAccessClass = (status: string) => {
  if (status === 'Open') return 'open';
  if (status === 'Watch') return 'risky';
  return 'blocked';
};

const settlementRiskClass = (risk: string) => {
  if (risk === 'Low') return 'open';
  if (risk === 'Medium') return 'risky';
  return 'blocked';
};

export function EarlyAssessmentPage() {
  return (
    <section className="page-grid">
      <div className="page-title-row">
        <div>
          <h2>Early Response Assessment</h2>
          <p>Risk-aware planning before a fresh Sentinel-1 flood mask is available.</p>
        </div>
        <button className="primary-action">Start early assessment</button>
      </div>

      <section className="early-mode-banner">
        <div>
          <span className="eyebrow">Mode: risk estimate</span>
          <h3>Pre-satellite assessment</h3>
          <p>
            Uses warning status, known flood-prone zones, river proximity, low-lying terrain,
            bridge watch points, and field updates before a fresh SAR flood mask is available.
          </p>
        </div>
        <div className="early-mode-status">
          <span>Latest Sentinel-1</span>
          <strong>Not yet available</strong>
          <small>Use early-risk layers until the next SAR scene is processed.</small>
        </div>
      </section>

      <div className="grid gap-4 xl:grid-cols-[minmax(0,0.95fr)_minmax(0,1.05fr)]">
        <section className="panel">
          <div className="section-heading">
            <span>Early risk inputs</span>
            <span className="status-pill strong">Unconfirmed</span>
          </div>
          <div className="early-factor-list">
            {earlyRiskFactors.map(([title, detail, level]) => (
              <article key={title}>
                <div>
                  <strong>{title}</strong>
                  <p>{detail}</p>
                </div>
                <span>{level}</span>
              </article>
            ))}
          </div>
        </section>

        <section className="panel">
          <div className="section-heading">
            <span>Assessment logic</span>
            <span className="status-pill">Before SAR pass</span>
          </div>
          <div className="early-logic-list">
            <article>
              <span>01</span>
              <div>
                <strong>Load pre-disaster risk layers</strong>
                <p>Flood-prone zones, rivers/canals, low-lying DEM areas, road crossings, and settlements.</p>
              </div>
            </article>
            <article>
              <span>02</span>
              <div>
                <strong>Apply warning and field status</strong>
                <p>District warning level and manual reports increase or override road and settlement risk.</p>
              </div>
            </article>
            <article>
              <span>03</span>
              <div>
                <strong>Produce preliminary operations output</strong>
                <p>Roads become open, watch, avoid, or blocked. Settlements become low, medium, or high risk.</p>
              </div>
            </article>
            <article>
              <span>04</span>
              <div>
                <strong>Update after satellite confirmation</strong>
                <p>When Sentinel-1 arrives, the observed flood mask replaces early-risk assumptions.</p>
              </div>
            </article>
          </div>
        </section>
      </div>

      <div className="grid gap-4 xl:grid-cols-2">
        <section className="panel">
          <div className="section-heading">
            <span>Road status before SAR pass</span>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Road or crossing</th>
                  <th>Status</th>
                  <th>Reason</th>
                </tr>
              </thead>
              <tbody>
                {earlyRoadRisks.map(([road, status, reason]) => (
                  <tr key={road}>
                    <td>{road}</td>
                    <td><span className={`access ${roadAccessClass(status)}`}>{status}</span></td>
                    <td>{reason}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="panel">
          <div className="section-heading">
            <span>Settlement watch list</span>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Settlement cluster</th>
                  <th>Risk</th>
                  <th>Why it is flagged</th>
                </tr>
              </thead>
              <tbody>
                {earlySettlementRisks.map(([settlement, risk, reason]) => (
                  <tr key={settlement}>
                    <td>{settlement}</td>
                    <td><span className={`access ${settlementRiskClass(risk)}`}>{risk}</span></td>
                    <td>{reason}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>

      <section className="panel workflow-panel">
        <button>Enter official warning</button>
        <button>Mark bridge watch point</button>
        <button>Add field road update</button>
        <button>Generate risk-aware route</button>
        <button>Switch to satellite mode</button>
      </section>
    </section>
  );
}
