import { createContext, useContext } from "react";

export const ThemeContext = createContext("dark");
export const useTheme = () => useContext(ThemeContext);

/** Lit une variable CSS du thème courant (pour Chart.js). */
export const cssVar = (name) =>
  getComputedStyle(document.documentElement).getPropertyValue(name).trim();

export const SEVERITY_COLORS = {
  CRITICAL: "#f43f5e",
  HIGH: "#fb923c",
  MEDIUM: "#facc15",
  LOW: "#38bdf8",
};

export const SERIES = ["#2f8cff", "#22d3ee", "#8b5cf6", "#f43f5e", "#22c55e",
  "#facc15", "#fb923c", "#ec4899", "#14b8a6", "#a3e635", "#6366f1", "#f97316",
  "#06b6d4", "#e11d48"];

export const pct = (x, digits = 1) =>
  x == null ? "-" : `${(x * 100).toFixed(digits)} %`;

export const fmtDate = (iso) => (iso ? iso.replace("T", " ") : "-");
