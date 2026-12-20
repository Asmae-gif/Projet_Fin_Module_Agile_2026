import { useEffect, useState } from "react";
import { getHistory, getStats } from "../api";
import { Pager } from "./ResultsTable";
import { Card, StatusBadge } from "./ui";
import { fmtDate, pct } from "../theme";

const EMPTY = { attack_type: "", label: "", date_from: "", date_to: "" };

export default function History({ compact = false }) {
  const [filters, setFilters] = useState(EMPTY);
  const [page, setPage] = useState(1);
  const [data, setData] = useState({ items: [], total: 0, pages: 1 });
  const [types, setTypes] = useState([]);
  const [error, setError] = useState("");

  const load = (p = page, f = filters) =>
    getHistory({ ...f, page: p, per_page: compact ? 8 : 15 })
      .then((d) => { setData(d); setError(""); })
      .catch((e) => setError(e.message));

  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => { load(page); }, [page]);
  useEffect(() => {
    if (!compact) getStats().then((s) => setTypes(Object.keys(s.by_type))).catch(() => {});
  }, [compact]);

  const set = (k) => (e) => setFilters({ ...filters, [k]: e.target.value });
  const apply = (f) => { setFilters(f); if (page === 1) load(1, f); else setPage(1); };

  return (
    <div className={compact ? "" : "page"}>
      <Card title={compact ? "Dernières détections" : "Historique des détections"}
        extra={<span className="chip">{data.total} détections</span>}>
        {!compact && (
          <form className="filters" onSubmit={(e) => { e.preventDefault(); apply(filters); }}>
            <label>Type d'attaque
              <select value={filters.attack_type} onChange={set("attack_type")}>
                <option value="">Tous les types</option>
                {types.map((t) => <option key={t} value={t}>{t}</option>)}
              </select>
            </label>
            <label>Étiquette
              <select value={filters.label} onChange={set("label")}>
                <option value="">Toutes</option>
                <option value="NORMAL">NORMAL</option>
                <option value="ATTACK">ATTACK</option>
              </select>
            </label>
            <label>Du<input type="date" value={filters.date_from} onChange={set("date_from")} /></label>
            <label>Au<input type="date" value={filters.date_to} onChange={set("date_to")} /></label>
            <div className="filters-actions">
              <button type="submit" className="btn btn-primary">Filtrer</button>
              <button type="button" className="btn btn-ghost" onClick={() => apply(EMPTY)}>Réinitialiser</button>
            </div>
          </form>
        )}
        {error && <div className="error">{error}</div>}
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr><th className="col-date">Date</th><th>�%tiquette</th><th>Type</th><th>Proba. attaque</th><th>Fichier source</th></tr>
            </thead>
            <tbody>
              {data.items.map((r) => (
                <tr key={r.id}>
                  <td className="muted col-date">{fmtDate(r.date)}</td>
                  <td><StatusBadge attack={r.label === "ATTACK"} /></td>
                  <td>{r.attack_type ?? <span className="muted">-</span>}</td>
                  <td>{pct(r.probability)}</td>
                  <td className="muted">{r.source_file}</td>
                </tr>
              ))}
              {data.items.length === 0 && <tr><td colSpan="5" className="muted center">Aucun résultat</td></tr>}
            </tbody>
          </table>
        </div>
        <Pager page={page} pages={data.pages} total={compact ? undefined : data.total} onChange={setPage} />
      </Card>
    </div>
  );
}
