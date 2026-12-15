import { useState } from "react";

const PAGE_SIZE = 20;

export default function ResultsTable({ results }) {
  const [page, setPage] = useState(0);
  const [filter, setFilter] = useState("all");

  const filtered = results.filter((r) =>
    filter === "all" ? true : filter === "attack" ? r.alert : !r.alert
  );
  const totalPages = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE));
  const start = page * PAGE_SIZE;
  const slice = filtered.slice(start, start + PAGE_SIZE);
  const hasProba = results.length > 0 && results[0].attack_probability !== undefined;

  function changeFilter(f) {
    setFilter(f);
    setPage(0);
  }

  return (
    <div className="panel">
      <div className="table-head">
        <h2 style={{ margin: 0 }}>Détail des flux</h2>
        <div className="filters">
          <button className={filter === "all" ? "active" : ""} onClick={() => changeFilter("all")}>Tous</button>
          <button className={filter === "attack" ? "active" : ""} onClick={() => changeFilter("attack")}>Attaques</button>
          <button className={filter === "normal" ? "active" : ""} onClick={() => changeFilter("normal")}>Normaux</button>
        </div>
      </div>

      <div className="table-wrap">
        <table className="results-table">
          <thead>
            <tr>
              <th>#</th>
              <th>Statut</th>
              <th>Type</th>
              <th>Confiance</th>
              {hasProba && <th>Proba. attaque</th>}
            </tr>
          </thead>
          <tbody>
            {slice.map((r, i) => (
              <tr key={start + i}>
                <td>{start + i + 1}</td>
                <td>
                  <span className={`badge ${r.alert ? "attack" : "normal"}`}>
                    {r.alert ? "🚨 ATTAQUE" : "✔ NORMAL"}
                  </span>
                </td>
                <td>{r.attack_type}</td>
                <td>
                  <div className="conf">
                    <div className="conf-track">
                      <div className="conf-fill" style={{ width: `${r.confidence * 100}%` }} />
                    </div>
                    <span>{(r.confidence * 100).toFixed(1)} %</span>
                  </div>
                </td>
                {hasProba && <td>{(r.attack_probability * 100).toFixed(2)} %</td>}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="pagination">
        <button onClick={() => setPage((p) => p - 1)} disabled={page === 0}>← Précédent</button>
        <span>Page {page + 1} / {totalPages}</span>
        <button onClick={() => setPage((p) => p + 1)} disabled={page >= totalPages - 1}>Suivant →</button>
      </div>
    </div>
  );
}