export default function AttackChart({ results }) {
  const counts = {};
  results.filter((r) => r.alert).forEach((r) => {
    counts[r.attack_type] = (counts[r.attack_type] || 0) + 1;
  });
  const rows = Object.entries(counts).sort((a, b) => b[1] - a[1]);
  const max = rows.length ? rows[0][1] : 1;

  return (
    <div className="panel">
      <h2>Types d'attaques détectées (sur les lignes affichées)</h2>
      {rows.length === 0 && <p className="empty">Aucune attaque détectée. ✅</p>}
      {rows.map(([name, n]) => (
        <div className="bar-row" key={name}>
          <span>{name}</span>
          <div className="bar-track">
            <div className="bar-fill" style={{ width: `${(n / max) * 100}%` }} />
          </div>
          <b>{n}</b>
        </div>
      ))}
    </div>
  );
}