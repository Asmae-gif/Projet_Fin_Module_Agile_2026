const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export async function predictCsv(file, threshold = 0.5) {
  const formData = new FormData();
  formData.append("file", file);

  let res;
  try {
    res = await fetch(`${API_URL}/predict/csv?threshold=${threshold}`, {
      method: "POST",
      body: formData,
    });
  } catch {
    throw new Error("Impossible de joindre le serveur. Le backend est-il lancé ?");
  }

  if (!res.ok) {
    let detail = `Erreur ${res.status}`;
    try {
      const err = await res.json();
      detail = typeof err.detail === "string" ? err.detail : JSON.stringify(err.detail);
    } catch {}
    throw new Error(detail);
  }
  return res.json();
}