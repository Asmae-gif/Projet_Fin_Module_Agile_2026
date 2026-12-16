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
async function getJson(path, params = {}) {
  const q = new URLSearchParams(
    Object.entries(params).filter(([, v]) => v !== "" && v != null)
  );
  let res;
  try {
    res = await fetch(`${API_URL}${path}?${q}`);
  } catch {
    throw new Error("Impossible de joindre le serveur. Le backend est-il lancé ?");
  }
  if (!res.ok) throw new Error(`Erreur ${res.status}`);
  return res.json();
}

export const getStats = () => getJson("/stats");
export const getHistory = (params) => getJson("/history", params);
export const getAlerts = (params) => getJson("/alerts", params);
export async function markAlertRead(id) {
  await fetch(`${API_URL}/alerts/${id}`, { method: "PATCH" });
}