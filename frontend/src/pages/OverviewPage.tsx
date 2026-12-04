import type { PageId } from '../data/prototypeData';
import { pipelineSteps } from '../data/prototypeData';

type OverviewPageProps = {
  onNavigate: (page: PageId) => void;
};

export function OverviewPage({ onNavigate }: OverviewPageProps) {
  return (
    <section className="page-grid">
      <div className="hero-panel">
        <div>
          <span className="eyebrow">Pakistan disaster operations prototype</span>
          <h2>Pakistan Flood Response Situation Room</h2>
          <p>
            ResQFlood follows NDMA and PDMA-style workflows: warnings, situation reports,
            operations and logistics, resource coordination, and risk-finance summaries for
            post-flood response teams.
          </p>
          <div className="hero-actions">
            <button onClick={() => onNavigate('early')}>Open early assessment</button>
            <button onClick={() => onNavigate('detection')}>Open satellite dashboard</button>
            <button onClick={() => onNavigate('reports')}>View situation reports</button>
            <button onClick={() => onNavigate('funding')}>Prepare funding brief</button>
          </div>
          <div className="gov-strip-cards">
            <span>Emergency helpline: 051-111-157-157</span>
            <span>Sindh flood helpline: 1080</span>
            <span>Latest SAR check: queued</span>
          </div>
        </div>
        <div className="product-snapshot">
          <div className="pakistan-map-visual" aria-label="Pakistan operations map">
            <img
              src="/assets/pakistan-satellite-base-map.jpg"
              alt="Full Pakistan satellite style base map showing terrain, coastline, and national boundary"
            />
            <span className="map-city marker-north" />
            <span className="map-city marker-central" />
            <span className="map-city active marker-south" />
          </div>
          <div className="snapshot-card">
            <strong>Pakistan</strong>
            <span>Full country monitoring view</span>
          </div>
        </div>
      </div>

      <div className="quick-actions">
        <button onClick={() => onNavigate('early')}>Run early risk assessment</button>
        <button onClick={() => onNavigate('alerts')}>Check advisories and alerts</button>
        <button onClick={() => onNavigate('routing')}>Open operations routing</button>
        <button onClick={() => onNavigate('relief')}>Allocate relief supplies</button>
        <button onClick={() => onNavigate('funding')}>Estimate risk finance</button>
      </div>

      <div className="overview-cards">
        <article>
          <span>01</span>
          <h3>Early Warning</h3>
          <p>Use latest available Sentinel-1 SAR scene and flood mask processing.</p>
        </article>
        <article>
          <span>02</span>
          <h3>Situation Report</h3>
          <p>Estimate people, households, crops, roads, and affected settlements.</p>
        </article>
        <article>
          <span>03</span>
          <h3>Response Coordination</h3>
          <p>Prioritize relief, select routes, locate centers, and calculate funding.</p>
        </article>
      </div>

      <section className="panel extension-panel">
        <div className="section-heading">
          <span>Implementation backbone</span>
          <span className="status-pill">PoC now | API-ready later</span>
        </div>
        <div className="pipeline-grid">
          {pipelineSteps.map(([step, title, detail]) => (
            <article key={step}>
              <span>{step}</span>
              <strong>{title}</strong>
              <p>{detail}</p>
            </article>
          ))}
        </div>
      </section>
    </section>
  );
}
