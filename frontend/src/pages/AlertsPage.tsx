import { alertNotifications } from '../data/prototypeData';

export function AlertsPage() {
  return (
    <section className="page-grid">
      <div className="page-title-row">
        <div>
          <h2>Forecasting, Advisories and Alert Notifications</h2>
          <p>Near-real-time satellite monitoring status, alert thresholds, and district notification queue.</p>
        </div>
        <button className="primary-action">Check latest SAR scene</button>
      </div>
      <div className="alert-notification-grid">
        {alertNotifications.map(([district, level, message, action]) => (
          <article key={district} className="panel alert-notification">
            <span className={`severity-dot severity-${level.toLowerCase()}`} />
            <div>
              <h3>{district}</h3>
              <strong>{level}</strong>
              <p>{message}</p>
            </div>
            <button>{action}</button>
          </article>
        ))}
      </div>
      <section className="panel workflow-panel">
        <button>Set watch area</button>
        <button>Configure alert threshold</button>
        <button>Publish advisory</button>
        <button>Notify district team</button>
        <button>Open helpline status</button>
        <button>Export alert bulletin</button>
      </section>
    </section>
  );
}
