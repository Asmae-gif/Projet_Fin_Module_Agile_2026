import { useRef, useState } from "react";
import { Icon } from "./ui";

export default function UploadForm({ onSubmit, loading }) {
  const [file, setFile] = useState(null);
  const [threshold, setThreshold] = useState(0.5);
  const [drag, setDrag] = useState(false);
  const input = useRef(null);

  const pick = (f) => f && f.name.toLowerCase().endsWith(".csv") && setFile(f);

  return (
    <div className="upload">
      <div
        className={`dropzone ${drag ? "drag" : ""} ${file ? "has-file" : ""}`}
        onClick={() => !loading && input.current?.click()}
        onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => { e.preventDefault(); setDrag(false); pick(e.dataTransfer.files[0]); }}
      >
        <input ref={input} type="file" accept=".csv" hidden disabled={loading}
          onChange={(e) => pick(e.target.files[0])} />
        <div className="drop-icon"><Icon name={file ? "file" : "upload"} size={26} /></div>
        {file ? (
          <>
            <b>{file.name}</b>
            <span>{(file.size / 1024).toFixed(1)} Ko · cliquer pour changer</span>
          </>
        ) : (
          <>
            <b>Glissez un fichier CSV ici</b>
            <span>ou cliquez pour parcourir · 78 colonnes CICIDS2017 · 5000 lignes max</span>
          </>
        )}
      </div>

      <div className="upload-controls">
        <label className="threshold">
          <span>Seuil de détection <b>{threshold.toFixed(2)}</b></span>
          <input type="range" min="0.05" max="0.95" step="0.05" value={threshold}
            disabled={loading} onChange={(e) => setThreshold(parseFloat(e.target.value))} />
          <small>Plus il est bas, plus le modèle signale de flux comme attaques.</small>
        </label>
        <button className="btn btn-primary" disabled={!file || loading}
          onClick={() => onSubmit(file, threshold)}>
          {loading ? "Analyse en cours…" : "Analyser"}
        </button>
      </div>
    </div>
  );
}
