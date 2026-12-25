import { useCallback, useEffect, useState } from "react";
import { formatAddisTime } from "../api/formatDate.js";
import { createRateSetting, getRateSettings } from "../api/rentals.js";

const INITIAL_FORM = {
  daily_rate: "0.50",
  late_rate: "0.50",
  loan_days: "15",
  max_extensions: "1",
  max_active: "2",
};

export default function RateSettingsPage() {
  const [current, setCurrent] = useState(null);
  const [history, setHistory] = useState([]);
  const [form, setForm] = useState(INITIAL_FORM);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const loadRates = useCallback(async () => {
    setLoading(true);
    try {
      const data = await getRateSettings();
      setCurrent(data.current);
      setHistory(data.history || []);
      if (data.current) {
        setForm({
          daily_rate: String(data.current.daily_rate),
          late_rate: String(data.current.late_rate),
          loan_days: String(data.current.loan_days),
          max_extensions: String(data.current.max_extensions),
          max_active: String(data.current.max_active),
        });
      }
    } catch (err) {
      setError(err.message || "Could not load rate settings.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadRates();
  }, [loadRates]);

  function handleChange(event) {
    const { name, value } = event.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setNotice("");
    setSubmitting(true);
    try {
      await createRateSetting({
        daily_rate: form.daily_rate,
        late_rate: form.late_rate,
        loan_days: Number(form.loan_days),
        max_extensions: Number(form.max_extensions),
        max_active: Number(form.max_active),
      });
      setNotice("New rate settings saved. Existing rentals keep their original rates.");
      await loadRates();
    } catch (err) {
      setError(err.message || "Could not save rate settings.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <section>
      <h2>Rate settings</h2>
      {error && <p className="alert alert-error">{error}</p>}
      {notice && <p className="alert alert-success">{notice}</p>}

      {current && (
        <div className="card">
          <h3>Current active settings</h3>
          <div className="student-meta" style={{ marginBottom: 0 }}>
            <span>
              <strong>Daily rate:</strong> {current.daily_rate} ETB/day
            </span>
            <span>
              <strong>Late rate:</strong> {current.late_rate} ETB/day
            </span>
            <span>
              <strong>Loan days:</strong> {current.loan_days}
            </span>
            <span>
              <strong>Max extensions:</strong> {current.max_extensions}
            </span>
            <span>
              <strong>Max active rentals:</strong> {current.max_active}
            </span>
            <span>
              <strong>Effective from:</strong> {formatAddisTime(current.effective_from)}
            </span>
          </div>
        </div>
      )}

      <div className="card">
        <h3>Update rate settings</h3>
        <form className="form-grid" onSubmit={handleSubmit}>
          <div className="form-two-col">
            <div className="field">
              <label htmlFor="daily_rate">Daily rate (ETB)</label>
              <input
                id="daily_rate"
                name="daily_rate"
                type="number"
                step="0.01"
                min="0"
                value={form.daily_rate}
                onChange={handleChange}
                required
              />
            </div>
            <div className="field">
              <label htmlFor="late_rate">Late rate (ETB)</label>
              <input
                id="late_rate"
                name="late_rate"
                type="number"
                step="0.01"
                min="0"
                value={form.late_rate}
                onChange={handleChange}
                required
              />
            </div>
          </div>

          <div className="form-two-col">
            <div className="field">
              <label htmlFor="loan_days">Loan days</label>
              <input
                id="loan_days"
                name="loan_days"
                type="number"
                min="1"
                max="365"
                value={form.loan_days}
                onChange={handleChange}
                required
              />
            </div>
            <div className="field">
              <label htmlFor="max_extensions">Max extensions</label>
              <input
                id="max_extensions"
                name="max_extensions"
                type="number"
                min="0"
                max="20"
                value={form.max_extensions}
                onChange={handleChange}
                required
              />
            </div>
          </div>

          <div className="field">
            <label htmlFor="max_active">Max active rentals per student</label>
            <input
              id="max_active"
              name="max_active"
              type="number"
              min="1"
              max="50"
              value={form.max_active}
              onChange={handleChange}
              required
            />
          </div>

          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? "Saving..." : "Save new rates"}
          </button>
        </form>
      </div>

      <div className="card">
        <h3>Rate history</h3>
        {loading ? (
          <p className="muted">Loading history...</p>
        ) : history.length === 0 ? (
          <p className="muted">No rate settings recorded.</p>
        ) : (
          <div className="student-list">
            {history.map((item) => (
              <article key={item.id} className="copy-row">
                <div className="student-meta" style={{ marginBottom: 0 }}>
                  <span>
                    <strong>
                      {item.daily_rate} ETB/day · late {item.late_rate} ETB/day
                    </strong>
                  </span>
                  <span>
                    {item.loan_days} days · max {item.max_active} active · max{" "}
                    {item.max_extensions} ext.
                  </span>
                  <span>Effective: {formatAddisTime(item.effective_from)}</span>
                </div>
              </article>
            ))}
          </div>
        )}
      </div>
    </section>
  );
}
