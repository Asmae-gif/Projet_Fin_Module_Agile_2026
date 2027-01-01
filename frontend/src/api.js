const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const TOKEN_KEY = "deepids_token";

export function getToken() {
  return sessionStorage.getItem(TOKEN_KEY);
}

export function setToken(token) {
  sessionStorage.setItem(TOKEN_KEY, token);
}

export function clearToken() {
  sessionStorage.removeItem(TOKEN_KEY);
}

export function getAuthHeaders() {
  const token = getToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function handleResponse(res) {
  if (res.status === 401) {
    clearToken();
    window.dispatchEvent(new Event("deepids:unauthorized"));
    throw new Error("Session expirée. Veuillez vous reconnecter.");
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

async function request(path, options = {}) {
  let res;
  try {
    res = await fetch(`${API_URL}${path}`, {
      ...options,
      headers: {
        ...(options.headers || {}),
        ...getAuthHeaders(),
      },
    });
  } catch {
    throw new Error("Impossible de joindre le serveur. Le backend est-il lancé ?");
  }
  return handleResponse(res);
}

export async function login(username, password) {
  let res;
  try {
    res = await fetch(`${API_URL}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
  } catch {
    throw new Error("Impossible de joindre le serveur. Le backend est-il lancé ?");
  }
  if (res.status === 429) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Trop de tentatives. Réessayez plus tard.");
  }
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Identifiants invalides.");
  }
  const data = await res.json();
  setToken(data.access_token);
  return data;
}

export async function getMe() {
  return request("/auth/me");
}

export async function predictCsv(file, threshold = 0.5) {
  const formData = new FormData();
  formData.append("file", file);
  return request(`/predict/csv?threshold=${threshold}`, {
    method: "POST",
    body: formData,
  });
}

async function getJson(path, params = {}) {
  const q = new URLSearchParams(
    Object.entries(params).filter(([, v]) => v !== "" && v != null)
  );
  const qs = q.toString();
  return request(`${path}${qs ? `?${qs}` : ""}`);
}

// "/summary" plutôt que "/stats" : les bloqueurs de pub bloquent les URL en "/stats?"
export const getStats = () => getJson("/summary");
export const getHistory = (params) => getJson("/history", params);
export const getAlerts = (params) => getJson("/alerts", params);
export async function markAlertRead(id) {
  await request(`/alerts/${id}`, { method: "PATCH" });
}
export async function markAllAlertsRead() {
  await request(`/alerts/read-all`, { method: "PATCH" });
}
export async function resetData() {
  return request(`/admin/reset-data`, { method: "POST" });
}
