import { useEffect, useRef, useState } from "react";
import Chart from "chart.js/auto";
import { getStats, getAlerts, markAlertRead } from "../api";
import History from "./History";

const COLORS = { CRITICAL: "#d32f2f", HIGH: "#f57c00", MEDIUM: "#fbc02d", LOW: "#1976d2" };

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [alerts, setAlerts] = useState({ items: [], unread: 0 });
  const [error, setError] = useState("");
  const canvas = useRef(null);
  const chart = useRef(null);

  const load = async () => {
    try {
      const [s, a] = await Promise.all([getStats(), getAlerts({ limit: 10 })]);
      setStats(s); setAlerts(a); setError("");
    } catch (e) { setError(e.message); }
  };

  useEffect(() => {
    load();
    const t = setInterval(load, 10000);
    return () => clearInterval(t);
  }, []);

  useEffect(() => {
    if (!stats || !canvas.current) return;
    const labels = Object.keys(stats.by_type);
    const data = Object.values(stats.by_type);
    if (chart.current) {
      chart.current.data.labels = labels;
      chart.current.data.datasets[0].data = data;
      chart.current.update();
      return;
    }
    chart.current = new Chart(canvas.current, {
      type: "doughnut",
      data: { labels, datasets: [{ data }] },
      options: { plugins: { legend: { position: "bottom" } } },
    });
  }, [stats]);

  useEffect(() => () => { chart.current?.destroy(); chart.current = null; }, []);

  const read = async (id) => { await markAlertRead(id); load(); };
  const card = { border: "1px solid #ccc", borderRadius: 8, padding: "12px 20px", minWidth: 120 };

  return (
    <div>
      <h2>Dashboard</h2>
      {error && <p style={{ color: "red" }}>{error}</p>}

      <div style={{ display: "flex", gap: 16, flexWrap: "wrap" }}>
        <div style={card}>Total<br /><b style={{ fontSize: 24 }}>{stats?.total ?? 0}</b></div>
        <div style={card}>Normaux<br /><b style={{ fontSize: 24 }}>{stats?.normal ?? 0}</b></div>
        <div style={card}>Attaques<br /><b style={{ fontSize: 24, color: "#d32f2f" }}>{stats?.attacks ?? 0}</b></div>
      </div>

      <h3>Répartition des types d'attaque</h3>
      <div style={{ maxWidth: 360 }}><canvas ref={canvas} /></div>
      {stats && stats.attacks === 0 && <p>Aucune attaque détectée pour le moment.</p>}

      <h3>
        Alertes{" "}
        <span style={{ background: "#d32f2f", color: "#fff", borderRadius: 10, padding: "2px 8px", fontSize: 14 }}>
          {alerts.unread}
        </span>
      </h3>
      <ul style={{ listStyle: "none", padding: 0 }}>
        {alerts.items.map((a) => (
          <li key={a.id} style={{ marginBottom: 4, opacity: a.status === "read" ? 0.5 : 1 }}>
            <b style={{ color: COLORS[a.severity] }}>{a.severity}</b>{" "}
            {a.date.replace("T", " ")} : {a.attack_type} ({(a.probability * 100).toFixed(0)} %)
            {a.status === "new" && <button style={{ marginLeft: 8 }} onClick={() => read(a.id)}>Lu</button>}
          </li>
        ))}
        {alerts.items.length === 0 && <li>Aucune alerte.</li>}
      </ul>

      <History compact />
    </div>
  );
}