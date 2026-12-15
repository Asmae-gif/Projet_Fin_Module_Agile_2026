import { useState } from "react";

export default function UploadForm({ onSubmit, loading }) {
  const [file, setFile] = useState(null);
  const [threshold, setThreshold] = useState(0.5);

  return (
    <div className="upload-form">
      <input
        type="file"
        accept=".csv"
        onChange={(e) => setFile(e.target.files[0] || null)}
        disabled={loading}
      />
      <label>
        Seuil : {threshold}
        <input
          type="range" min="0" max="1" step="0.05"
          value={threshold}
          onChange={(e) => setThreshold(parseFloat(e.target.value))}
          disabled={loading}
        />
      </label>
      <button onClick={() => onSubmit(file, threshold)} disabled={!file || loading}>
        {loading ? "Analyse en cours..." : "Analyser le CSV"}
      </button>
    </div>
  );
}