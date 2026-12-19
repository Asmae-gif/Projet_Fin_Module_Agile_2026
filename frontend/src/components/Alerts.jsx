import { useEffect, useState } from "react";
import { getAlerts, markAlertRead, markAllAlertsRead } from "../api";
import { Card, SeverityBadge } from "./ui";
import { fmtDate, pct, SEVERITY_COLORS } from "../theme";

export default function Alerts({ onAlertsChange }) {
  const [severity, setSeverity] = useState("");
  const [status, setStatus] = useState("");
  const [data, setData] = useState({ items: [], unread: 0 });
  const [error, setError] = useState("");

  const load = () =>
    getAlerts({ severity, status, limit: 200 })
      .then((d) => { setData(d); setError(""); onAlertsChange?.(d.unread); })
      .catch((e) => setError(e.message));

  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => { load(); }, [severity, status]);

  return (
    <div className="page">
      <Card title="Alertes d'intrusion"
        extra={<button className="btn btn-primary" disabled={!data.unread}
          onClick={async () => { await markAllAlertsRead(); load(); }}>Tout marquer comme lu</button>}>
        <div className="toolbar">
          <div className="segmented">
            {["", ...Object.keys(SEVERITY_COLORS)].map((s) => (
              <button key={s || "all"} className={severity === s ? "on" : ""} onClick={() => setSeverity(s)}>
                {s || "Toutes"}
              </button>
            ))}
          </div>
          <div className="segmented">
            {[["", "Toutes"], ["new", `Non lues (${data.unread})`], ["read", "Lues"]].map(([k, l]) => (
              <button key={k || "all"} className={status === k ? "on" : ""} onClick={() => setStatus(k)}>{l}</button>
            ))}
          </div>
        </div>
        {error && <div className="error">{error}</div>}
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr><th>Sévérité</th><th>Date</th><th>Type</th><th>Probabilité</th><th>Fichier</th><th></th></tr>
            </thead>
            <tbody>
              {data.items.map((a) => (
                <tr key={a.id} className={a.status === "read" ? "is-read" : ""}>
                  <td><SeverityBadge severity={a.severity} /></td>
                  <td className="muted">{fmtDate(a.date)}</td>
                  <td><b>{a.attack_type}</b></td>
                  <td>{pct(a.probability)}</td>
                  <td className="muted">{a.source_file}</td>
                  <td className="right">
                    {a.status === "new"
                      ? <button className="btn-ghost" onClick={async () => { await markAlertRead(a.id); load(); }}>Marquer lu</button>
                      : <span className="muted small">lue</span>}
                  </td>
                </tr>
              ))}
              {data.items.length === 0 && <tr><td colSpan="6" className="muted center">Aucune alerte</td></tr>}
            </tbody>
          </table>
        </div>
        <p className="muted small">200 alertes les plus récentes affichées.</p>
      </Card>
    </div>
  );
}
