import UploadForm from "./UploadForm";
import ResultsTable from "./ResultsTable";
import { DoughnutChart } from "./Charts";
import { Card, Empty, Gauge, Kpi, Loader, SeverityBadge } from "./ui";
import { SERIES } from "../theme";

export default function ScanPage({ data, loading, error, onSubmit }) {
  const rate = data?.analyzed_rows ? data.intrusions_detected / data.analyzed_rows : 0;
  const types = Object.entries(data?.attack_types || {}).sort((a, b) => b[1] - a[1]);
  const maxSeverity = data?.max_severity || "NONE";

  return (
    <div className="page">
      <Card title="Analyser un fichier de trafic">
        <UploadForm onSubmit={onSubmit} loading={loading} />
      </Card>

      {loading && <Loader>Le mod��le CNN-1D analyse les flux�?�</Loader>}
      {error && <div className="error">{error}</div>}

      {data && (
        <>
          <div className="grid grid-analyse">
            <Card className="span-2" title="RǸsultat de l'analyse"
              extra={<span className="chip">{data.filename}</span>}>
              <div className="kpis">
                <Kpi label="Flux analysǸs" value={data.analyzed_rows} />
                <Kpi label="Trafic normal" value={data.normal_detected} tone="ok" />
                <Kpi label="Attaques" value={data.intrusions_detected} tone="danger" />
              </div>
            </Card>
            <Card title="Taux d'attaque" className="center">
              <Gauge value={rate} label="des flux" color={rate > 0.5 ? "var(--danger)" : "var(--accent)"} />
            </Card>
          </div>

          <Card title="RǸcapitulatif de l'analyse">
            <div className="analysis-summary">
              <div className="summary-item">
                <span className="muted">Intrusions dǸtectǸes</span>
                <b className={data.intrusions_detected > 0 ? "text-danger" : "text-ok"}>{data.intrusions_detected}</b>
              </div>
              <div className="summary-item">
                <span className="muted">SǸvǸritǸ maximale</span>
                {maxSeverity === "NONE" ? <span className="muted">Aucune</span> : <SeverityBadge severity={maxSeverity} />}
              </div>
              <div className="summary-item summary-types">
                <span className="muted">RǸpartition par type</span>
                {types.length ? (
                  <div className="type-chips">
                    {types.map(([t, n]) => <span key={t} className="chip">{t}: {n}</span>)}
                  </div>
                ) : <span className="muted">Aucune intrusion</span>}
              </div>
            </div>
          </Card>

          <div className="grid grid-2">
            <Card title="Types d'attaque dǸtectǸs">
              {types.length ? (
                <DoughnutChart labels={types.map((t) => t[0])} values={types.map((t) => t[1])}
                  colors={SERIES} centerValue={data.intrusions_detected} centerLabel="attaques" />
              ) : <Empty>Aucune attaque dǸtectǸe dans ce fichier.</Empty>}
            </Card>
            <Card title="DǸtail des flux" extra={<span className="muted small">100 premi��res lignes</span>}>
              <ResultsTable results={data.predictions} />
            </Card>
          </div>
        </>
      )}
    </div>
  );
}
