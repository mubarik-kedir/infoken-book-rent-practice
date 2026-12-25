import { useCallback, useEffect, useState } from "react";
import { getBook, listBooks } from "../api/books.js";
import { formatAddisTime } from "../api/formatDate.js";
import { createRental, getRateSettings, listRentals } from "../api/rentals.js";
import { listStudents } from "../api/students.js";

export default function NewRentalPage() {
  const [rate, setRate] = useState(null);
  const [students, setStudents] = useState([]);
  const [studentSearch, setStudentSearch] = useState("");
  const [selectedStudentId, setSelectedStudentId] = useState("");

  const [books, setBooks] = useState([]);
  const [bookSearch, setBookSearch] = useState("");
  const [selectedBookId, setSelectedBookId] = useState("");
  const [copies, setCopies] = useState([]);
  const [selectedCopyId, setSelectedCopyId] = useState("");

  const [activeRentals, setActiveRentals] = useState([]);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const loadStudents = useCallback(async (searchValue = "") => {
    const data = await listStudents({ isActive: "true", search: searchValue });
    setStudents(data);
  }, []);

  const loadBooks = useCallback(async (searchValue = "") => {
    const data = await listBooks({ search: searchValue, page: 1, pageSize: 50 });
    setBooks(data.results || []);
  }, []);

  const loadActiveRentals = useCallback(async () => {
    const data = await listRentals({ active: "true" });
    setActiveRentals(data);
  }, []);

  const loadBookCopies = useCallback(async (bookId) => {
    if (!bookId) {
      setCopies([]);
      setSelectedCopyId("");
      return;
    }
    const detail = await getBook(bookId);
    setCopies(detail.copies || []);
    const firstAvailable = (detail.copies || []).find((c) => c.status === "available");
    setSelectedCopyId(firstAvailable ? String(firstAvailable.id) : "");
  }, []);

  useEffect(() => {
    Promise.all([
      getRateSettings().then((data) => setRate(data.current)),
      loadStudents(""),
      loadBooks(""),
      loadActiveRentals(),
    ]).catch((err) => setError(err.message || "Could not load borrowing data."));
  }, [loadActiveRentals, loadBooks, loadStudents]);

  async function handleBookChange(event) {
    const nextBookId = event.target.value;
    setSelectedBookId(nextBookId);
    setError("");
    try {
      await loadBookCopies(nextBookId);
    } catch (err) {
      setError(err.message || "Could not load copies for this book.");
    }
  }

  async function handleIssueRental(event) {
    event.preventDefault();
    setError("");
    setNotice("");
    setSubmitting(true);
    try {
      const created = await createRental({
        student_id: Number(selectedStudentId),
        copy_id: Number(selectedCopyId),
      });
      setNotice(
        `Issued ${created.copy_code} (${created.book_title}) to ${created.student_login_id}. ` +
          `Due ${created.due_date} (${created.daily_rate} ETB/day, late ${created.late_rate} ETB/day).`,
      );
      setSelectedCopyId("");
      await Promise.all([loadBookCopies(selectedBookId), loadActiveRentals(), loadBooks(bookSearch)]);
    } catch (err) {
      setError(err.message || "Could not issue rental.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <section>
      <h2>New rental</h2>

      {rate && (
        <div className="card">
          <div className="student-meta" style={{ marginBottom: 0 }}>
            <span>
              <strong>Active rates:</strong> {rate.daily_rate} ETB/day · Late fee:{" "}
              {rate.late_rate} ETB/day · Loan period: {rate.loan_days} days · Max active rentals:{" "}
              {rate.max_active}
            </span>
          </div>
        </div>
      )}

      {error && <p className="alert alert-error">{error}</p>}
      {notice && <p className="alert alert-success">{notice}</p>}

      <div className="card">
        <h3>Issue a book copy</h3>
        <form className="form-grid" onSubmit={handleIssueRental}>
          <div className="toolbar" style={{ marginBottom: 0 }}>
            <input
              type="search"
              aria-label="Filter active students"
              placeholder="Filter active students by ID or name"
              value={studentSearch}
              onChange={(e) => setStudentSearch(e.target.value)}
            />
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => loadStudents(studentSearch).catch((err) => setError(err.message))}
            >
              Filter
            </button>
          </div>

          <div className="field">
            <label htmlFor="rental_student">Active student *</label>
            <select
              id="rental_student"
              value={selectedStudentId}
              onChange={(e) => setSelectedStudentId(e.target.value)}
              required
            >
              <option value="">Select active student</option>
              {students.map((student) => (
                <option key={student.id} value={student.id}>
                  {student.full_name ? `${student.full_name} (${student.login_id})` : student.login_id}
                </option>
              ))}
            </select>
          </div>

          <div className="toolbar" style={{ marginBottom: 0 }}>
            <input
              type="search"
              aria-label="Filter books"
              placeholder="Filter books by title, author, ISBN, or category"
              value={bookSearch}
              onChange={(e) => setBookSearch(e.target.value)}
            />
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => loadBooks(bookSearch).catch((err) => setError(err.message))}
            >
              Filter
            </button>
          </div>

          <div className="field">
            <label htmlFor="rental_book">Book *</label>
            <select
              id="rental_book"
              value={selectedBookId}
              onChange={handleBookChange}
              required
            >
              <option value="">Select book</option>
              {books.map((book) => (
                <option key={book.id} value={book.id}>
                  {book.title} ({book.available_copies}/{book.total_copies} available)
                </option>
              ))}
            </select>
          </div>

          <div className="field">
            <label htmlFor="rental_copy">Physical copy *</label>
            <select
              id="rental_copy"
              value={selectedCopyId}
              onChange={(e) => setSelectedCopyId(e.target.value)}
              required
              disabled={!selectedBookId}
            >
              <option value="">
                {selectedBookId ? "Select an available copy" : "Select a book first"}
              </option>
              {copies.map((copy) => (
                <option
                  key={copy.id}
                  value={copy.id}
                  disabled={copy.status !== "available"}
                >
                  {copy.copy_code} ({copy.status})
                </option>
              ))}
            </select>
          </div>

          <button
            type="submit"
            className="btn btn-primary"
            disabled={submitting || !selectedStudentId || !selectedCopyId}
          >
            {submitting ? "Issuing..." : "Issue rental"}
          </button>
        </form>
      </div>

      <div className="card">
        <h3>Active rentals ({activeRentals.length})</h3>
        {activeRentals.length === 0 ? (
          <p className="muted">No active rentals yet.</p>
        ) : (
          <div className="student-list">
            {activeRentals.map((rental) => (
              <article key={rental.id} className="student-card">
                <div className="student-card-header">
                  <strong>
                    {rental.book_title} ({rental.copy_code})
                  </strong>
                  <span
                    className={`badge ${rental.is_overdue ? "badge-lost" : "badge-rented"}`}
                  >
                    {rental.is_overdue ? "Overdue" : "Active"}
                  </span>
                </div>
                <div className="student-meta" style={{ marginBottom: 0 }}>
                  <span>
                    <strong>Student:</strong> {rental.student_name || rental.student_login_id} (
                    {rental.student_login_id})
                  </span>
                  <span>
                    <strong>Borrowed:</strong> {formatAddisTime(rental.borrowed_at)}
                  </span>
                  <span>
                    <strong>Due date:</strong> {rental.due_date}
                  </span>
                  <span>
                    <strong>Rates:</strong> {rental.daily_rate} ETB/day · Late {rental.late_rate}{" "}
                    ETB/day
                  </span>
                </div>
              </article>
            ))}
          </div>
        )}
      </div>
    </section>
  );
}
