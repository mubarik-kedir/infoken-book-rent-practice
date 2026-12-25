import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/useAuth.js";

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [loginId, setLoginId] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const redirectTo = location.state?.from || "/";

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await login({ login_id: loginId, password });
      navigate(redirectTo, { replace: true });
    } catch (err) {
      setError(err.message || "Could not sign in.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <section className="card narrow-card">
      <h2>Login</h2>
      {error && <p className="alert alert-error">{error}</p>}

      <form className="form-grid" onSubmit={handleSubmit}>
        <div className="field">
          <label htmlFor="login_id">Login ID</label>
          <input
            id="login_id"
            name="login_id"
            type="text"
            autoComplete="username"
            placeholder="e.g. UGR/1234/15"
            value={loginId}
            onChange={(e) => setLoginId(e.target.value)}
            required
          />
          <span className="field-hint">University IDs containing &quot;/&quot; are supported.</span>
        </div>

        <div className="field">
          <label htmlFor="password">Password</label>
          <input
            id="password"
            name="password"
            type="password"
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </div>

        <button type="submit" className="btn btn-primary" disabled={submitting}>
          {submitting ? "Signing in..." : "Login"}
        </button>
      </form>

      <p className="muted">
        New student? <Link to="/register">Register here</Link>.
      </p>
    </section>
  );
}
