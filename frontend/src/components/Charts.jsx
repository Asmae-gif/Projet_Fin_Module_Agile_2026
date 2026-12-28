import { useEffect, useRef } from "react";
import Chart from "chart.js/auto";
import { cssVar, useTheme } from "../theme";

/** Crée/recrée un graphique Chart.js quand les données ou le thème changent. */
function useChart(build, deps) {
  const canvas = useRef(null);
  const theme = useTheme();
  useEffect(() => {
    if (!canvas.current) return;
    Chart.defaults.color = cssVar("--muted");
    Chart.defaults.font.family = cssVar("--font");
    const chart = new Chart(canvas.current, build());
    return () => chart.destroy();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, theme]);
  return canvas;
}

/** Texte au centre de l'anneau, dessiné dans la zone du graphique. */
const centerText = (value, label) => ({
  id: "centerText",
  afterDraw(chart) {
    const { ctx, chartArea: a } = chart;
    const x = (a.left + a.right) / 2;
    const y = (a.top + a.bottom) / 2;
    ctx.save();
    ctx.textAlign = "center";
    ctx.fillStyle = cssVar("--text");
    ctx.font = `700 22px ${cssVar("--font")}`;
    ctx.fillText(String(value), x, y + 2);
    ctx.fillStyle = cssVar("--muted");
    ctx.font = `12px ${cssVar("--font")}`;
    ctx.fillText(label, x, y + 20);
    ctx.restore();
  },
});

export function DoughnutChart({ labels, values, colors, centerValue, centerLabel = "" }) {
  const canvas = useChart(() => ({
    type: "doughnut",
    data: {
      labels,
      datasets: [{
        data: values, backgroundColor: colors,
        borderColor: cssVar("--card-solid"), borderWidth: 3, hoverOffset: 6,
      }],
    },
    options: {
      cutout: "70%", maintainAspectRatio: false,
      layout: { padding: 8 },
      plugins: { legend: { display: false } },
    },
    plugins: centerValue != null ? [centerText(centerValue, centerLabel)] : [],
  }), [JSON.stringify(labels), JSON.stringify(values), centerValue]);

  const total = values.reduce((a, b) => a + b, 0) || 1;
  return (
    <div className="doughnut-wrap">
      <div className="chart-box doughnut"><canvas ref={canvas} /></div>
      <ul className="legend">
        {labels.map((l, i) => (
          <li key={l} title={l}>
            <i style={{ background: colors[i % colors.length] }} />
            <span>{l}</span>
            <b>{values[i]}</b>
            <small>{Math.round((values[i] / total) * 100)}%</small>
          </li>
        ))}
      </ul>
    </div>
  );
}

export function StackedBarChart({ labels, series }) {
  const canvas = useChart(() => ({
    type: "bar",
    data: {
      labels,
      datasets: series.map((s) => ({
        label: s.label, data: s.values, backgroundColor: s.color,
        borderRadius: 6, borderSkipped: false, maxBarThickness: 34,
      })),
    },
    options: {
      maintainAspectRatio: false,
      plugins: { legend: { position: "top", align: "end", labels: { boxWidth: 10, usePointStyle: true } } },
      scales: {
        x: { stacked: true, grid: { display: false } },
        y: { stacked: true, beginAtZero: true, grid: { color: cssVar("--grid") } },
      },
    },
  }), [JSON.stringify(labels), JSON.stringify(series.map((s) => s.values))]);

  return <div className="chart-box"><canvas ref={canvas} /></div>;
}
