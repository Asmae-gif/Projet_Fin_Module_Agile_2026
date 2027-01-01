import { useEffect, useState } from "react";
import { getAlerts, markAlertRead, markAllAlertsRead } from "../api";
import { Pager } from "./ResultsTable";
import { Card, SeverityBadge } from "./ui";
import { fmtDate, pct, SEVERITY_COLORS } from "../theme";

export default function Alerts({ onAlertsChange }) {
  const [severity, setSeverity] = useState("");
  const [status, setStatus] = useState("");
  const [page, setPage] = useState(1);
  const [data, setData] = useState({ items: [], total: 0, pages: 1, unread: 0 });
  const [error, setError] = useState("");

  const load = (p = page, s = severity, st = status) =>
    getAlerts({ severity: s, status: st, page: p, per_page: 20 })
      .then((d) => { setData(d); setError(""); onAlertsChange?.(d.unread); })
      .catch((e) => setError(e.message));

  useEffect(() => { load(page, severity, status); }, [page, severity, status]);

  const changeSeverity = (s) => { setSeverity(s); setPage(1); };
  const changeStatus = (s) => { setStatus(s); setPage(1); };

  return (
    <div className="page">
      <Card title="Alertes d'intrusion"
        extra={<button className="btn btn-primary" disabled={!data.unread}
          onClick={async () => { await markAllAlertsRead(); load(1, severity, status); setPage(1); }}>Tout marquer comme lu</button>}>
        <div className="toolbar">
          <div className="segmented">
            {["", ...Object.keys(SEVERITY_COLORS)].map((s) => (
              <button key={s || "all"} className={severity === s ? "on" : ""} onClick={() => changeSeverity(s)}>
                {s || "Toutes"}
              </button>
            ))}
          </div>
          <div className="segmented">
            {[["", "Toutes"], ["new", `Non lues (${data.unread})`], ["read", "Lues"]].map(([k, l]) => (
              <button key={k || "all"} className={status === k ? "on" : ""} onClick={() => changeStatus(k)}>{l}</button>
            ))}
          </div>
        </div>
        {error && <div className="error">{error}</div>}
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr><th>SǸvǸritǸ</th><th className="col-date">Date</th><th>Type</th><th>ProbabilitǸ</th><th>Fichier</th><th></th></tr>
            </thead>
            <tbody>
              {data.items.map((a) => (
                <tr key={a.id} className={a.status === "read" ? "is-read" : ""}>
                  <td><SeverityBadge severity={a.severity} /></td>
                  <td className="muted col-date">{fmtDate(a.date)}</td>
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
        <Pager page={page} pages={data.pages} total={data.total} onChange={setPage} />
      </Card>
    </div>
  );
}
