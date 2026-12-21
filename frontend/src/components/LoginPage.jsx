import { useState } from "react";
import { login } from "../api";
import { Card } from "./ui";

export default function LoginPage({ onLogin }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = await login(username.trim(), password);
      onLogin(data);
    } catch (err) {
      setError(err.message || "Identifiants invalides.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="login-page">
      <Card title="Connexion DeepIDS" className="login-card">
        <p className="muted small">Connectez-vous pour accéder à la plateforme.</p>
        <form className="login-form" onSubmit={handleSubmit}>
          <label>Nom d'utilisateur
            <input type="text" value={username} onChange={(e) => setUsername(e.target.value)}
              autoComplete="username" required maxLength={150} />
          </label>
          <label>Mot de passe
            <input type="password" value={password} onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password" required maxLength={256} />
          </label>
          {error && <div className="error">{error}</div>}
          <button className="btn btn-primary" type="submit" disabled={loading || !username || !password}>
            {loading ? "Connexion..." : "Se connecter"}
          </button>
        </form>
      </Card>
    </div>
  );
}
