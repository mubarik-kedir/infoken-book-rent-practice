import { useEffect, useState } from "react";
import { formatAddisTime } from "../api/formatDate.js";
import { listMyRentals } from "../api/rentals.js";

export default function MyRentalsPage() {
  const [rentals, setRentals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    listMyRentals()
      .then((data) => setRentals(data))
      .catch((err) => setError(err.message || "Could not load your rentals."))
      .finally(() => setLoading(false));
  }, []);

  return (
    <section>
      <h2>My rentals</h2>
      {error && <p className="alert alert-error">{error}</p>}

      <div className="card">
        {loading ? (
          <p className="muted">Loading your rentals...</p>
        ) : rentals.length === 0 ? (
          <p className="muted">You do not have any rentals yet.</p>
        ) : (
          <div className="student-list">
            {rentals.map((rental) => {
              const statusLabel = rental.returned_at
                ? "Returned"
                : rental.is_overdue
                  ? "Overdue"
                  : "Active";
              const badgeClass = rental.returned_at
                ? "badge-available"
                : rental.is_overdue
                  ? "badge-lost"
                  : "badge-rented";

              return (
                <article key={rental.id} className="student-card">
                  <div className="student-card-header">
                    <strong>{rental.book_title}</strong>
                    <span className={`badge ${badgeClass}`}>{statusLabel}</span>
                  </div>
                  <div className="student-meta" style={{ marginBottom: 0 }}>
                    <span>
                      <strong>Copy code:</strong> {rental.copy_code}
                    </span>
                    <span>
                      <strong>Borrowed:</strong> {formatAddisTime(rental.borrowed_at)}
                    </span>
                    <span>
                      <strong>Due date:</strong> {rental.due_date}
                    </span>
                    {rental.returned_at && (
                      <span>
                        <strong>Returned:</strong> {formatAddisTime(rental.returned_at)}
                      </span>
                    )}
                    <span>
                      <strong>Daily rate:</strong> {rental.daily_rate} ETB ·{" "}
                      <strong>Late rate:</strong> {rental.late_rate} ETB/day
                    </span>
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </div>
    </section>
  );
}
