import { useEffect, useState } from "react";
import { getHistory } from "../api";

export default function History({ compact = false }) {
  const [filters, setFilters] = useState({ attack_type: "", label: "", date_from: "", date_to: "" });
  const [page, setPage] = useState(1);
  const [data, setData] = useState({ items: [], total: 0, pages: 1 });
  const [error, setError] = useState("");

  const load = (p = page, f = filters) =>
    getHistory({ ...f, page: p, per_page: compact ? 10 : 15 })
      .then((d) => { setData(d); setError(""); })
      .catch((e) => setError(e.message));

  useEffect(() => { load(page); }, [page]);

  const set = (k) => (e) => setFilters({ ...filters, [k]: e.target.value });
  const submit = (e) => { e.preventDefault(); setPage(1); load(1); };
  const reset = () => {
    const empty = { attack_type: "", label: "", date_from: "", date_to: "" };
    setFilters(empty); setPage(1); load(1, empty);
  };

  return (
    <section>
      <h2>{compact ? "Dernières détections" : "Historique des détections"}</h2>
      {!compact && (
        <form onSubmit={submit} style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 12 }}>
          <input placeholder="Type d'attaque" value={filters.attack_type} onChange={set("attack_type")} />
          <select value={filters.label} onChange={set("label")}>
            <option value="">Tous</option>
            <option value="NORMAL">NORMAL</option>
            <option value="ATTACK">ATTACK</option>
          </select>
          <input type="date" value={filters.date_from} onChange={set("date_from")} />
          <input type="date" value={filters.date_to} onChange={set("date_to")} />
          <button type="submit">Filtrer</button>
          <button type="button" onClick={reset}>Réinitialiser</button>
        </form>
      )}
      {error && <p style={{ color: "red" }}>{error}</p>}
      <table style={{ width: "100%", borderCollapse: "collapse" }}>
        <thead>
          <tr><th>Date</th><th>Étiquette</th><th>Type</th><th>Probabilité</th><th>Fichier</th></tr>
        </thead>
        <tbody>
          {data.items.map((r) => (
            <tr key={r.id}>
              <td>{r.date.replace("T", " ")}</td>
              <td>{r.label}</td>
              <td>{r.attack_type ?? "-"}</td>
              <td>{r.probability != null ? (r.probability * 100).toFixed(1) + " %" : "-"}</td>
              <td>{r.source_file}</td>
            </tr>
          ))}
          {data.items.length === 0 && <tr><td colSpan="5">Aucun résultat</td></tr>}
        </tbody>
      </table>
      <div style={{ marginTop: 8 }}>
        <button disabled={page <= 1} onClick={() => setPage(page - 1)}>◀</button>
        <span> Page {page}/{data.pages} ({data.total} résultats) </span>
        <button disabled={page >= data.pages} onClick={() => setPage(page + 1)}>▶</button>
      </div>
    </section>
  );
}