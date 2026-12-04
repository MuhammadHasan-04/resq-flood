import { reliefRows } from '../data/prototypeData';
import type { Copy } from '../data/prototypeData';

export function ReliefTable({ t }: { t: Copy }) {
  return (
    <section className="panel">
      <div className="section-heading">
        <span>{t.priority}</span>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Settlement</th>
              <th>Priority</th>
              <th>People</th>
              <th>Access</th>
              <th>Estimated demand</th>
            </tr>
          </thead>
          <tbody>
            {reliefRows.map((row) => (
              <tr key={row[0]}>
                {row.map((cell) => <td key={cell}>{cell}</td>)}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
