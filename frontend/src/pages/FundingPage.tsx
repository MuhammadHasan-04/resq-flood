import { fundingItems } from '../data/prototypeData';

export function FundingPage() {
  const total = 'Rs. 58.9M';

  return (
    <section className="page-grid">
      <div className="page-title-row">
        <div>
          <h2>Risk Finance and Funding Requirement</h2>
          <p>Summarize estimated response cost for food, shelter, medical support, transport, and urgent relief gaps.</p>
        </div>
        <button className="primary-action">Prepare funding brief</button>
      </div>
      <section className="funding-total">
        <span>Estimated immediate response financing need</span>
        <strong>{total}</strong>
        <button>Download finance summary</button>
      </section>
      <div className="funding-grid">
        {fundingItems.map(([title, amount, detail]) => (
          <article key={title} className="panel funding-card">
            <span>{amount}</span>
            <h3>{title}</h3>
            <p>{detail}</p>
            <button>View calculation</button>
          </article>
        ))}
      </div>
    </section>
  );
}
