import { useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/useAuth.js";

const INITIAL_FORM = {
  university_id: "",
  login_id: "",
  full_name: "",
  phone: "",
  email: "",
  department: "",
  year: "",
  password: "",
  confirm_password: "",
};

export default function RegisterPage() {
  const { register } = useAuth();
  const [form, setForm] = useState(INITIAL_FORM);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [submitting, setSubmitting] = useState(false);

  function handleChange(event) {
    const { name, value } = event.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setSuccess("");

    if (form.password !== form.confirm_password) {
      setError("Passwords do not match.");
      return;
    }

    setSubmitting(true);
    try {
      const payload = {
        university_id: form.university_id,
        login_id: form.login_id,
        full_name: form.full_name,
        phone: form.phone,
        email: form.email,
        department: form.department,
        password: form.password,
      };
      if (form.year !== "") {
        payload.year = Number(form.year);
      }
      const created = await register(payload);
      setSuccess(
        `Registration received for ${created.login_id}. Your account is inactive until staff verifies and activates it.`,
      );
      setForm(INITIAL_FORM);
    } catch (err) {
      setError(err.message || "Registration failed.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <section className="card narrow-card">
      <h2>Student Registration</h2>
      <p className="muted">
        After registering, your account stays inactive until library staff activates it.
      </p>

      {error && <p className="alert alert-error">{error}</p>}
      {success && <p className="alert alert-success">{success}</p>}

      <form className="form-grid" onSubmit={handleSubmit}>
        <div className="field">
          <label htmlFor="university_id">University ID *</label>
          <input
            id="university_id"
            name="university_id"
            type="text"
            placeholder="e.g. UGR/1234/15"
            value={form.university_id}
            onChange={handleChange}
            required
          />
        </div>

        <div className="field">
          <label htmlFor="login_id">Login ID (optional)</label>
          <input
            id="login_id"
            name="login_id"
            type="text"
            placeholder="Defaults to your University ID"
            value={form.login_id}
            onChange={handleChange}
          />
        </div>

        <div className="field">
          <label htmlFor="full_name">Full name *</label>
          <input
            id="full_name"
            name="full_name"
            type="text"
            value={form.full_name}
            onChange={handleChange}
            required
          />
        </div>

        <div className="form-two-col">
          <div className="field">
            <label htmlFor="phone">Phone</label>
            <input
              id="phone"
              name="phone"
              type="text"
              value={form.phone}
              onChange={handleChange}
            />
          </div>
          <div className="field">
            <label htmlFor="email">Email</label>
            <input
              id="email"
              name="email"
              type="email"
              value={form.email}
              onChange={handleChange}
            />
          </div>
        </div>

        <div className="form-two-col">
          <div className="field">
            <label htmlFor="department">Department</label>
            <input
              id="department"
              name="department"
              type="text"
              value={form.department}
              onChange={handleChange}
            />
          </div>
          <div className="field">
            <label htmlFor="year">Year</label>
            <input
              id="year"
              name="year"
              type="number"
              min="1"
              max="10"
              value={form.year}
              onChange={handleChange}
            />
          </div>
        </div>

        <div className="field">
          <label htmlFor="password">Password *</label>
          <input
            id="password"
            name="password"
            type="password"
            autoComplete="new-password"
            value={form.password}
            onChange={handleChange}
            required
          />
          <span className="field-hint">
            Must pass Django password rules (at least 8 characters, not common or all numbers).
          </span>
        </div>

        <div className="field">
          <label htmlFor="confirm_password">Confirm password *</label>
          <input
            id="confirm_password"
            name="confirm_password"
            type="password"
            autoComplete="new-password"
            value={form.confirm_password}
            onChange={handleChange}
            required
          />
        </div>

        <button type="submit" className="btn btn-primary" disabled={submitting}>
          {submitting ? "Submitting..." : "Register"}
        </button>
      </form>

      <p className="muted">
        Already activated? <Link to="/login">Login here</Link>.
      </p>
    </section>
  );
}
