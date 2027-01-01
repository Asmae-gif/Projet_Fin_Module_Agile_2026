import { SEVERITY_COLORS } from "../theme";

export function Card({ title, extra, className = "", children }) {
  return (
    <section className={`card ${className}`}>
      {(title || extra) && (
        <header className="card-head">
          {title && <h3>{title}</h3>}
          {extra}
        </header>
      )}
      {children}
    </section>
  );
}

export function Kpi({ label, value, tone = "accent", hint }) {
  return (
    <div className={`kpi kpi-${tone}`}>
      <span className="kpi-label">{label}</span>
      <span className="kpi-value">{value}</span>
      {hint && <span className="kpi-hint">{hint}</span>}
    </div>
  );
}

/** Jauge circulaire (arc de 270°), value entre 0 et 1. */
export function Gauge({ value = 0, label, color = "var(--accent)", size = 150 }) {
  const r = 52;
  const c = 2 * Math.PI * r;
  const arc = c * 0.75;
  const v = Math.max(0, Math.min(1, value || 0));
  return (
    <div className="gauge" style={{ width: size }}>
      <svg viewBox="0 0 120 120">
        <circle cx="60" cy="60" r={r} className="gauge-track"
          strokeDasharray={`${arc} ${c}`} transform="rotate(135 60 60)" />
        <circle cx="60" cy="60" r={r} className="gauge-fill" stroke={color}
          strokeDasharray={`${arc * v} ${c}`} transform="rotate(135 60 60)" />
      </svg>
      <div className="gauge-center">
        <b>{Math.round(v * 100)}%</b>
        {label && <span>{label}</span>}
      </div>
    </div>
  );
}

export function SeverityBadge({ severity }) {
  return (
    <span className="sev" style={{ "--sev": SEVERITY_COLORS[severity] || "#888" }}>
      {severity}
    </span>
  );
}

export function StatusBadge({ attack }) {
  return (
    <span className={`status ${attack ? "status-attack" : "status-ok"}`}>
      {attack ? "ATTACK" : "BENIGN"}
    </span>
  );
}

export function ProgressBar({ value, color = "var(--accent)" }) {
  return (
    <div className="bar">
      <div className="bar-fill" style={{ width: `${Math.min(100, value * 100)}%`, background: color }} />
    </div>
  );
}

export function Empty({ children }) {
  return <p className="empty">{children}</p>;
}

export function Loader({ children }) {
  return <div className="loader"><span className="spinner" />{children}</div>;
}

const P = {
  shield: "M12 3l7 3v5c0 4.5-3 8.3-7 9.5C8 19.3 5 15.5 5 11V6l7-3z",
  upload: "M12 16V4m0 0l-4 4m4-4l4 4M4 16v3a1 1 0 001 1h14a1 1 0 001-1v-3",
  grid: "M4 4h7v7H4zM13 4h7v4h-7zM13 10h7v10h-7zM4 13h7v7H4z",
  clock: "M12 7v5l3 2M12 21a9 9 0 110-18 9 9 0 010 18z",
  bell: "M6 8a6 6 0 1112 0c0 7 3 8 3 8H3s3-1 3-8M10 20a2 2 0 004 0",
  sun: "M12 4V2m0 20v-2m8-8h2M2 12h2m13.7-5.7l1.4-1.4M4.9 19.1l1.4-1.4m11.4 0l1.4 1.4M4.9 4.9l1.4 1.4M12 17a5 5 0 100-10 5 5 0 000 10z",
  moon: "M20 14.5A8 8 0 119.5 4a6.5 6.5 0 0010.5 10.5z",
  file: "M14 3H6a1 1 0 00-1 1v16a1 1 0 001 1h12a1 1 0 001-1V8l-5-5zm0 0v5h5",
  check: "M5 12l5 5L20 7",
};

export function Icon({ name, size = 18 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor"
      strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d={P[name]} />
    </svg>
  );
}
