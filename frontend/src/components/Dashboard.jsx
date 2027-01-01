import { useEffect, useState } from "react";
import { getAlerts, getStats, markAlertRead } from "../api";
import { DoughnutChart, StackedBarChart } from "./Charts";
import History from "./History";
import { Card, Empty, Gauge, Kpi, ProgressBar, SeverityBadge } from "./ui";
import { cssVar, fmtDate, pct, SERIES, SEVERITY_COLORS } from "../theme";

export default function Dashboard({ onAlertsChange, onOpenAlerts }) {
  const [stats, setStats] = useState(null);
  const [alerts, setAlerts] = useState({ items: [], unread: 0 });
  const [error, setError] = useState("");

  const load = async () => {
    try {
      const [s, a] = await Promise.all([getStats(), getAlerts({ limit: 6 })]);
      setStats(s); setAlerts(a); setError("");
      onAlertsChange?.(a.unread);
    } catch (e) { setError(e.message); }
  };

  useEffect(() => {
    load();
    const t = setInterval(load, 10000);
    return () => clearInterval(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const read = async (id) => { await markAlertRead(id); load(); };

  const s = stats || { total: 0, normal: 0, attacks: 0, by_type: {}, by_severity: {}, recent_analyses: [] };
  const types = Object.entries(s.by_type);
  const sevTotal = Object.values(s.by_severity).reduce((a, b) => a + b, 0) || 1;
  const recent = s.recent_analyses || [];

  return (
    <div className="page">
      {error && <div className="error">{error}</div>}

      <div className="grid grid-analyse">
        <Card className="span-2" title="Activité du système"
          extra={<span className="chip">{recent.length} dernières analyses</span>}>
          <div className="kpis">
            <Kpi label="Flux analysés" value={s.total.toLocaleString("fr-FR")} />
            <Kpi label="Normaux" value={s.normal.toLocaleString("fr-FR")} tone="ok" />
            <Kpi label="Attaques" value={s.attacks.toLocaleString("fr-FR")} tone="danger" />
          </div>
          {recent.length ? (
            <StackedBarChart
              labels={recent.map((r) => `${(r.source_file || "").slice(0, 14)} · ${r.date.slice(11, 16)}`)}
              series={[
                { label: "Normaux", values: recent.map((r) => r.total - r.attacks), color: cssVar("--ok") || "#22c55e" },
                { label: "Attaques", values: recent.map((r) => r.attacks), color: cssVar("--danger") || "#f43f5e" },
              ]} />
          ) : <Empty>Aucune analyse pour le moment : lancez-en une depuis l'onglet Analyse.</Empty>}
        </Card>

        <Card title="Taux d'attaque" className="center">
          <Gauge value={s.total ? s.attacks / s.total : 0} label="du trafic"
            color={s.total && s.attacks / s.total > 0.5 ? "var(--danger)" : "var(--accent)"} />
          <button className="unread" onClick={onOpenAlerts}>
            <b>{alerts.unread}</b> alerte{alerts.unread > 1 ? "s" : ""} non lue{alerts.unread > 1 ? "s" : ""}
          </button>
        </Card>
      </div>

      <div className="grid grid-3">
        <Card title="Répartition des types d'attaque">
          {types.length ? (
            <DoughnutChart labels={types.map((t) => t[0])} values={types.map((t) => t[1])}
              colors={SERIES} centerValue={s.attacks} centerLabel="attaques" />
          ) : <Empty>Aucune attaque détectée pour le moment.</Empty>}
        </Card>

        <Card title="Sévérité des alertes">
          <div className="sev-list">
            {Object.entries(SEVERITY_COLORS).map(([k, color]) => {
              const n = s.by_severity[k] || 0;
              return (
                <div key={k} className="sev-row">
                  <div className="sev-row-head"><SeverityBadge severity={k} /><span>{n} · {pct(n / sevTotal, 0)}</span></div>
                  <ProgressBar value={n / sevTotal} color={color} />
                </div>
              );
            })}
          </div>
          <p className="muted small">CRITICAL ≥ 95 % · HIGH ≥ 85 % · MEDIUM ≥ 70 % · LOW &lt; 70 %</p>
        </Card>

        <Card title="Alertes récentes" extra={<button className="link" onClick={onOpenAlerts}>Tout voir</button>}>
          <ul className="alert-list">
            {alerts.items.map((a) => (
              <li key={a.id} className={a.status === "read" ? "is-read" : ""}>
                <span className="dot" style={{ background: SEVERITY_COLORS[a.severity] }} />
                <div>
                  <b>{a.attack_type}</b> <span className="muted">{pct(a.probability, 0)}</span>
                  <small>{fmtDate(a.date)} · {a.source_file}</small>
                </div>
                {a.status === "new" && <button className="btn-ghost" onClick={() => read(a.id)}>Lu</button>}
              </li>
            ))}
            {alerts.items.length === 0 && <Empty>Aucune alerte.</Empty>}
          </ul>
        </Card>
      </div>

      <History compact />
    </div>
  );
}
