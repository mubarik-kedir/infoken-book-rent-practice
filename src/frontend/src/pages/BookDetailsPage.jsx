import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { addBookCopy, getBook, updateBookCopy } from "../api/books.js";
import { useAuth } from "../context/useAuth.js";

const MANUAL_STATUSES = ["available", "damaged", "lost"];

export default function BookDetailsPage() {
  const { bookId } = useParams();
  const { user } = useAuth();
  const isStaff = user?.role === "STAFF" || user?.role === "ADMIN";

  const [book, setBook] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [newCopyCode, setNewCopyCode] = useState("");
  const [newCopyStatus, setNewCopyStatus] = useState("available");
  const [addingCopy, setAddingCopy] = useState(false);

  const [editingCopyId, setEditingCopyId] = useState(null);
  const [editCopyCode, setEditCopyCode] = useState("");
  const [editCopyStatus, setEditCopyStatus] = useState("available");

  const loadBook = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const data = await getBook(bookId);
      setBook(data);
    } catch (err) {
      setError(err.message || "Could not load book details.");
    } finally {
      setLoading(false);
    }
  }, [bookId]);

  useEffect(() => {
    loadBook();
  }, [loadBook]);

  async function handleAddCopy(event) {
    event.preventDefault();
    setError("");
    setNotice("");
    setAddingCopy(true);
    try {
      const created = await addBookCopy(bookId, {
        copy_code: newCopyCode,
        status: newCopyStatus,
      });
      setNotice(`Added copy ${created.copy_code}.`);
      setNewCopyCode("");
      setNewCopyStatus("available");
      await loadBook();
    } catch (err) {
      setError(err.message || "Could not add copy.");
    } finally {
      setAddingCopy(false);
    }
  }

  function startEditCopy(copy) {
    setError("");
    setNotice("");
    setEditingCopyId(copy.id);
    setEditCopyCode(copy.copy_code);
    setEditCopyStatus(copy.status === "rented" ? "available" : copy.status);
  }

  async function handleSaveCopy(copy) {
    setError("");
    setNotice("");
    const payload = { copy_code: editCopyCode };
    if (copy.status !== "rented") {
      payload.status = editCopyStatus;
    }
    try {
      const updated = await updateBookCopy(copy.id, payload);
      setNotice(`Updated copy ${updated.copy_code}.`);
      setEditingCopyId(null);
      await loadBook();
    } catch (err) {
      setError(err.message || "Could not update copy.");
    }
  }

  if (loading) {
    return <p className="muted">Loading book details...</p>;
  }

  if (!book) {
    return (
      <section className="card">
        <p className="alert alert-error">{error || "Book not found."}</p>
        <Link to="/books" className="btn btn-secondary btn-sm">
          Back to books
        </Link>
      </section>
    );
  }

  return (
    <section>
      <div className="section-header">
        <h2>{book.title}</h2>
        <Link to="/books" className="btn btn-secondary btn-sm">
          Back to books
        </Link>
      </div>

      {error && <p className="alert alert-error">{error}</p>}
      {notice && <p className="alert alert-success">{notice}</p>}

      <div className="card">
        <div className="student-card-header">
          <strong>Book details</strong>
          <span
            className={`badge ${book.available_copies > 0 ? "badge-available" : "badge-lost"}`}
          >
            {book.available_copies} / {book.total_copies} available
          </span>
        </div>
        <div className="student-meta">
          <span>
            <strong>Authors:</strong>{" "}
            {book.authors.length > 0 ? book.authors.map((a) => a.name).join(", ") : "—"}
          </span>
          <span>
            <strong>Category:</strong> {book.category?.name || "—"}
          </span>
          <span>
            <strong>ISBN:</strong> {book.isbn || "—"}
          </span>
          <span>
            <strong>Publisher:</strong> {book.publisher || "—"}
          </span>
          <span>
            <strong>Publication year:</strong> {book.publication_year || "—"}
          </span>
        </div>
      </div>

      <div className="card">
        <h3>Physical copies ({book.copies.length})</h3>

        {isStaff && (
          <form className="toolbar" onSubmit={handleAddCopy}>
            <input
              type="text"
              aria-label="New copy code"
              placeholder="Copy code (e.g. BK-001)"
              value={newCopyCode}
              onChange={(e) => setNewCopyCode(e.target.value)}
              required
            />
            <select
              aria-label="New copy status"
              value={newCopyStatus}
              onChange={(e) => setNewCopyStatus(e.target.value)}
            >
              {MANUAL_STATUSES.map((st) => (
                <option key={st} value={st}>
                  {st}
                </option>
              ))}
            </select>
            <button type="submit" className="btn btn-primary btn-sm" disabled={addingCopy}>
              {addingCopy ? "Adding..." : "Add copy"}
            </button>
          </form>
        )}

        {book.copies.length === 0 ? (
          <p className="muted">No physical copies recorded yet.</p>
        ) : (
          <div className="student-list">
            {book.copies.map((copy) => (
              <div key={copy.id} className="copy-row">
                {editingCopyId === copy.id ? (
                  <div className="toolbar" style={{ width: "100%", marginBottom: 0 }}>
                    <input
                      type="text"
                      aria-label="Copy code"
                      value={editCopyCode}
                      onChange={(e) => setEditCopyCode(e.target.value)}
                    />
                    {copy.status !== "rented" ? (
                      <select
                        aria-label="Copy status"
                        value={editCopyStatus}
                        onChange={(e) => setEditCopyStatus(e.target.value)}
                      >
                        {MANUAL_STATUSES.map((st) => (
                          <option key={st} value={st}>
                            {st}
                          </option>
                        ))}
                      </select>
                    ) : (
                      <span className="badge badge-rented">rented (locked)</span>
                    )}
                    <div className="button-row">
                      <button
                        type="button"
                        className="btn btn-primary btn-sm"
                        onClick={() => handleSaveCopy(copy)}
                      >
                        Save
                      </button>
                      <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        onClick={() => setEditingCopyId(null)}
                      >
                        Cancel
                      </button>
                    </div>
                  </div>
                ) : (
                  <>
                    <div>
                      <strong>{copy.copy_code}</strong>{" "}
                      <span className={`badge badge-${copy.status}`}>{copy.status}</span>
                    </div>
                    {isStaff && (
                      <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        onClick={() => startEditCopy(copy)}
                      >
                        Edit
                      </button>
                    )}
                  </>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </section>
  );
}
