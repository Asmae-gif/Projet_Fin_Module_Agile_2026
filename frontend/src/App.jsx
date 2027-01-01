import { useEffect, useState } from "react";
import { clearToken, getMe, getStats, predictCsv, resetData } from "./api";
import ScanPage from "./components/ScanPage";
import Dashboard from "./components/Dashboard";
import History from "./components/History";
import Alerts from "./components/Alerts";
import LoginPage from "./components/LoginPage";
import { Icon, ProgressBar } from "./components/ui";
import { ThemeContext } from "./theme";
import "./App.css";

const NAV = [
  ["analyse", "Analyse", "upload"],
  ["dashboard", "Dashboard", "grid"],
  ["history", "Historique", "clock"],
  ["alerts", "Alertes", "bell"],
];
const TITLES = {
  analyse: "Analyse de trafic",
  dashboard: "Tableau de bord",
  history: "Historique",
  alerts: "Alertes",
};

export default function App() {
  const [view, setViewState] = useState(() => {
    const h = window.location.hash.slice(1);
    return TITLES[h] ? h : "analyse";
  });
  const setView = (v) => { setViewState(v); window.history.replaceState(null, "", `#${v}`); };
  const [theme, setTheme] = useState(() => localStorage.getItem("theme") || "dark");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [stats, setStats] = useState(null);
  const [online, setOnline] = useState(true);
  const [user, setUser] = useState(null);
  const [authReady, setAuthReady] = useState(false);
  const [resetting, setResetting] = useState(false);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("theme", theme);
  }, [theme]);

  useEffect(() => {
    let mounted = true;
    getMe()
      .then((u) => { if (mounted) setUser(u); })
      .catch(() => { clearToken(); if (mounted) setUser(null); })
      .finally(() => { if (mounted) setAuthReady(true); });
    const onUnauthorized = () => { clearToken(); setUser(null); };
    window.addEventListener("deepids:unauthorized", onUnauthorized);
    return () => { mounted = false; window.removeEventListener("deepids:unauthorized", onUnauthorized); };
  }, []);

  const refreshStats = () => {
    if (!user) return Promise.resolve();
    return getStats().then((s) => { setStats(s); setOnline(true); }).catch((e) => {
      if (String(e.message || "").includes("Session expirée")) return;
      setOnline(false);
    });
  };

  useEffect(() => {
    if (!user) return;
    refreshStats();
    const t = setInterval(refreshStats, 10000);
    return () => clearInterval(t);
  }, [user]);

  async function handleSubmit(file, threshold) {
    setLoading(true); setError(""); setData(null);
    try {
      setData(await predictCsv(file, threshold));
      refreshStats();
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  function handleLogout() {
    clearToken();
    setUser(null);
    setData(null);
    setStats(null);
    setError("");
  }

  async function handleResetData() {
    const ok = window.confirm(
      "Remettre à zéro les données ?\n\nToutes les détections et alertes seront supprimées. Les comptes utilisateurs seront conservés."
    );
    if (!ok) return;
    setResetting(true);
    try {
      await resetData();
      setData(null);
      await refreshStats();
      setError("");
      window.alert("Données remises à zéro (détections et alertes supprimées).");
    } catch (e) {
      setError(e.message || "Erreur lors de la remise à zéro.");
    } finally {
      setResetting(false);
    }
  }

  if (!authReady) {
    return <div className="login-page"><div className="muted">Chargement...</div></div>;
  }

  if (!user) {
    return (
      <ThemeContext.Provider value={theme}>
        <div className="login-page-wrap">
          <div className="login-topbar">
            <div className="brand">
              <div className="brand-logo"><Icon name="shield" size={22} /></div>
              <div><b>DeepIDS</b><span>CNN-1D — CICIDS2017</span></div>
            </div>
            <div className="theme-switch" role="group" aria-label="Thème">
              <button className={theme === "light" ? "on" : ""} onClick={() => setTheme("light")}><Icon name="sun" size={16} /> Clair</button>
              <button className={theme === "dark" ? "on" : ""} onClick={() => setTheme("dark")}><Icon name="moon" size={16} /> Sombre</button>
            </div>
          </div>
          <LoginPage onLogin={(d) => setUser({ username: d.username, is_admin: d.is_admin })} />
        </div>
      </ThemeContext.Provider>
    );
  }

  const unread = stats?.unread_alerts ?? 0;
  const setUnread = (n) => setStats((s) => (s ? { ...s, unread_alerts: n } : s));
  const top = Object.entries(stats?.by_type || {}).slice(0, 6);
  const topMax = top.length ? top[0][1] : 1;

  return (
    <ThemeContext.Provider value={theme}>
      <div className="shell">
        <aside className="sidebar">
          <div className="brand">
            <div className="brand-logo"><Icon name="shield" size={22} /></div>
            <div><b>DeepIDS</b><span>CNN-1D — CICIDS2017</span></div>
          </div>

          <nav className="nav">
            {NAV.map(([k, label, icon]) => (
              <button key={k} className={view === k ? "active" : ""} onClick={() => setView(k)}>
                <Icon name={icon} />
                <span>{label}</span>
                {k === "alerts" && unread > 0 && <em className="nav-badge">{unread > 999 ? "999+" : unread}</em>}
              </button>
            ))}
          </nav>

          <div className="side-card">
            <h4>Top types d'attaque</h4>
            {top.length === 0 && <p className="muted small">Aucune donnée</p>}
            {top.map(([t, n]) => (
              <div key={t} className="side-row">
                <span>{t}</span>
                <ProgressBar value={n / topMax} />
              </div>
            ))}
          </div>

          {user.is_admin && (
            <div className="side-card side-admin">
              <h4>Administration</h4>
              <p className="muted small">Supprime les détections et alertes. Les comptes utilisateurs sont conservés.</p>
              <button className="btn-danger" onClick={handleResetData} disabled={resetting}>
                {resetting ? "Remise à zéro..." : "Remettre les données à zéro"}
              </button>
            </div>
          )}

          <div className="side-user">
            <div className="side-user-info">
              <b>{user.username}</b>
              <span className="muted small">{user.is_admin ? "Administrateur" : "Analyste"}</span>
            </div>
            <button className="btn-ghost" onClick={handleLogout}>Déconnexion</button>
          </div>
        </aside>

        <main className="main">
          <header className="topbar">
            <div>
              <h1>{TITLES[view]}</h1>
              <span className={`api-status ${online ? "up" : "down"}`}>
                {online ? "API connectée" : "API injoignable : le backend est-il lancé ?"}
              </span>
            </div>
            <div className="theme-switch" role="group" aria-label="Thème">
              <button className={theme === "light" ? "on" : ""} onClick={() => setTheme("light")}><Icon name="sun" size={16} /> Clair</button>
              <button className={theme === "dark" ? "on" : ""} onClick={() => setTheme("dark")}><Icon name="moon" size={16} /> Sombre</button>
            </div>
          </header>

          {view === "analyse" && <ScanPage data={data} loading={loading} error={error} onSubmit={handleSubmit} />}
          {view === "dashboard" && <Dashboard onAlertsChange={setUnread} onOpenAlerts={() => setView("alerts")} />}
          {view === "history" && <History />}
          {view === "alerts" && <Alerts onAlertsChange={setUnread} />}
        </main>
      </div>
    </ThemeContext.Provider>
  );
}
