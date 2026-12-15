import { useState } from "react";
import { predictCsv } from "./api";
import UploadForm from "./components/UploadForm";
import ResultsTable from "./components/ResultsTable";
import AttackChart from "./components/AttackChart";
import "./App.css";

export default function App() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(file, threshold) {
    setLoading(true);
    setError("");
    setData(null);
    try {
      setData(await predictCsv(file, threshold));
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  const rate = data && data.analyzed_rows
    ? ((data.intrusions_detected / data.analyzed_rows) * 100).toFixed(1)
    : 0;

  return (
    <div className="container">
      <div className="header">
        <div className="logo">🛡️</div>
        <div>
          <h1>DeepIDS</h1>
          <p>Détection d'intrusions réseau par CNN-1D · CICIDS2017</p>
        </div>
      </div>

      <UploadForm onSubmit={handleSubmit} loading={loading} />

      {loading && (
        <div className="loading"><div className="spinner" /> Analyse en cours, patientez...</div>
      )}
      {error && <div className="alert-error">❌ {error}</div>}

      {data && (
        <>
          <div className="stats">
            <div className="stat accent"><div className="label">Flux analysés</div><div className="value">{data.analyzed_rows}</div></div>
            <div className="stat ok"><div className="label">Trafic normal</div><div className="value">{data.normal_detected}</div></div>
            <div className="stat danger"><div className="label">Attaques détectées</div><div className="value">{data.intrusions_detected}</div></div>
            <div className="stat"><div className="label">Taux d'attaque</div><div className="value">{rate} %</div></div>
          </div>

          <AttackChart results={data.predictions} />
          <ResultsTable results={data.predictions} />
          <p className="empty">Fichier : {data.filename} · 100 premières lignes affichées.</p>
        </>
      )}
    </div>
  );
}