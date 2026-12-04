import { useState } from 'react';
import { reports } from '../data/prototypeData';

export function ReportsPage() {
  const [selectedYear, setSelectedYear] = useState('2022');
  const [openReportId, setOpenReportId] = useState(reports[0].id);
  const filteredReports = reports.filter((report) => report.year === selectedYear);

  return (
    <section className="page-grid">
      <div className="page-title-row">
        <div>
          <h2>Situation Reports and Flood Archive</h2>
          <p>Select a date or year, then open a report card for assessment details and response notes.</p>
        </div>
        <div className="report-controls">
          <input type="date" defaultValue="2022-09-06" />
          <select value={selectedYear} onChange={(event) => setSelectedYear(event.target.value)}>
            <option>2022</option>
            <option>2023</option>
            <option>2024</option>
          </select>
          <button className="primary-action">Generate sitrep</button>
        </div>
      </div>
      <div className="report-grid">
        {filteredReports.map((report) => (
          <article key={report.id} className="panel report-card">
            <button className="report-toggle" onClick={() => setOpenReportId(report.id)}>
              <span>{report.date}</span>
              <strong>{report.title}</strong>
              <small>{report.district} | {report.severity}</small>
            </button>
            {openReportId === report.id ? (
              <div className="report-details">
                <p>{report.summary}</p>
                {report.details.map((detail) => <span key={detail}>{detail}</span>)}
                <div className="report-actions">
                  <button>View map</button>
                  <button>Export situation report</button>
                  <button>Send to district team</button>
                </div>
              </div>
            ) : null}
          </article>
        ))}
      </div>
    </section>
  );
}
