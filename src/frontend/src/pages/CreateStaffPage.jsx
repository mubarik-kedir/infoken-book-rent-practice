import { useState } from "react";
import { createStaff } from "../api/students.js";

const INITIAL_FORM = {
  login_id: "",
  full_name: "",
  phone: "",
  email: "",
  password: "",
};

export default function CreateStaffPage() {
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
    setSubmitting(true);
    try {
      const created = await createStaff(form);
      setSuccess(`Created staff account ${created.login_id}.`);
      setForm(INITIAL_FORM);
    } catch (err) {
      setError(err.message || "Could not create staff account.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <section className="card narrow-card">
      <h2>Add staff account</h2>
      <p className="muted">Admin only. Creates a STAFF account that can manage students.</p>

      {error && <p className="alert alert-error">{error}</p>}
      {success && <p className="alert alert-success">{success}</p>}

      <form className="form-grid" onSubmit={handleSubmit}>
        <div className="field">
          <label htmlFor="staff_login_id">Login ID *</label>
          <input
            id="staff_login_id"
            name="login_id"
            type="text"
            value={form.login_id}
            onChange={handleChange}
            required
          />
        </div>

        <div className="field">
          <label htmlFor="staff_full_name">Full name *</label>
          <input
            id="staff_full_name"
            name="full_name"
            type="text"
            value={form.full_name}
            onChange={handleChange}
            required
          />
        </div>

        <div className="form-two-col">
          <div className="field">
            <label htmlFor="staff_phone">Phone</label>
            <input
              id="staff_phone"
              name="phone"
              type="text"
              value={form.phone}
              onChange={handleChange}
            />
          </div>
          <div className="field">
            <label htmlFor="staff_email">Email</label>
            <input
              id="staff_email"
              name="email"
              type="email"
              value={form.email}
              onChange={handleChange}
            />
          </div>
        </div>

        <div className="field">
          <label htmlFor="staff_password">Temporary password *</label>
          <input
            id="staff_password"
            name="password"
            type="password"
            autoComplete="new-password"
            value={form.password}
            onChange={handleChange}
            required
          />
        </div>

        <button type="submit" className="btn btn-primary" disabled={submitting}>
          {submitting ? "Creating..." : "Create staff"}
        </button>
      </form>
    </section>
  );
}
