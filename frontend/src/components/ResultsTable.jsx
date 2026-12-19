import { useState } from "react";
import { ProgressBar, StatusBadge } from "./ui";
import { pct } from "../theme";

const PAGE_SIZE = 15;
const FILTERS = [["all", "Tous"], ["attack", "Attaques"], ["normal", "Normaux"]];

export default function ResultsTable({ results }) {
  const [page, setPage] = useState(0);
  const [filter, setFilter] = useState("all");

  const filtered = results
    .map((r, i) => ({ ...r, n: i + 1 }))
    .filter((r) => (filter === "all" ? true : filter === "attack" ? r.alert : !r.alert));
  const pages = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE));
  const slice = filtered.slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE);

  return (
    <>
      <div className="segmented">
        {FILTERS.map(([k, l]) => (
          <button key={k} className={filter === k ? "on" : ""}
            onClick={() => { setFilter(k); setPage(0); }}>{l}</button>
        ))}
      </div>
      <div className="table-wrap">
        <table className="table">
          <thead>
            <tr><th>#</th><th>Statut</th><th>Type</th><th>Confiance</th><th>Proba. attaque</th></tr>
          </thead>
          <tbody>
            {slice.map((r) => (
              <tr key={r.n}>
                <td className="muted">{r.n}</td>
                <td><StatusBadge attack={r.alert} /></td>
                <td>{r.alert ? r.attack_type : <span className="muted">-</span>}</td>
                <td className="conf">
                  <ProgressBar value={r.confidence} color={r.alert ? "var(--danger)" : "var(--ok)"} />
                  <span>{pct(r.confidence)}</span>
                </td>
                <td>{pct(r.attack_probability, 2)}</td>
              </tr>
            ))}
            {slice.length === 0 && <tr><td colSpan="5" className="muted center">Aucun flux</td></tr>}
          </tbody>
        </table>
      </div>
      <Pager page={page + 1} pages={pages} onChange={(p) => setPage(p - 1)} />
    </>
  );
}

export function Pager({ page, pages, total, onChange }) {
  return (
    <div className="pager">
      <button disabled={page <= 1} onClick={() => onChange(page - 1)}>‹</button>
      <span>Page <b>{page}</b> / {pages}{total != null && ` · ${total} résultats`}</span>
      <button disabled={page >= pages} onClick={() => onChange(page + 1)}>›</button>
    </div>
  );
}
