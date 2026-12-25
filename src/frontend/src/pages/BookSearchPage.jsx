import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listBooks, listCategories } from "../api/books.js";
import { useAuth } from "../context/useAuth.js";

const PAGE_SIZE = 10;

export default function BookSearchPage() {
  const { user } = useAuth();
  const [books, setBooks] = useState([]);
  const [categories, setCategories] = useState([]);
  const [search, setSearch] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("");
  const [page, setPage] = useState(1);
  const [count, setCount] = useState(0);
  const [hasNext, setHasNext] = useState(false);
  const [hasPrev, setHasPrev] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadBooks = useCallback(async (searchValue, categoryValue, pageNumber) => {
    setLoading(true);
    setError("");
    try {
      const data = await listBooks({
        search: searchValue,
        category: categoryValue,
        page: pageNumber,
        pageSize: PAGE_SIZE,
      });
      setBooks(data.results || []);
      setCount(data.count || 0);
      setHasNext(Boolean(data.next));
      setHasPrev(Boolean(data.previous));
    } catch (err) {
      setError(err.message || "Could not load books.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    listCategories()
      .then((data) => setCategories(data))
      .catch(() => {});
    loadBooks("", "", 1);
  }, [loadBooks]);

  function handleSearchSubmit(event) {
    event.preventDefault();
    setPage(1);
    loadBooks(search, categoryFilter, 1);
  }

  function handleCategoryChange(event) {
    const nextCategory = event.target.value;
    setCategoryFilter(nextCategory);
    setPage(1);
    loadBooks(search, nextCategory, 1);
  }

  function goToPage(nextPage) {
    setPage(nextPage);
    loadBooks(search, categoryFilter, nextPage);
  }

  const totalPages = Math.max(1, Math.ceil(count / PAGE_SIZE));

  return (
    <section>
      <div className="section-header">
        <h2>Books</h2>
        {(user?.role === "STAFF" || user?.role === "ADMIN") && (
          <Link to="/manage/books" className="btn btn-primary btn-sm">
            Manage books
          </Link>
        )}
      </div>

      {error && <p className="alert alert-error">{error}</p>}

      <div className="card">
        <form className="toolbar" onSubmit={handleSearchSubmit}>
          <input
            type="search"
            aria-label="Search books"
            placeholder="Search by title, author, ISBN, or category"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <select
            aria-label="Filter by category"
            value={categoryFilter}
            onChange={handleCategoryChange}
          >
            <option value="">All categories</option>
            {categories.map((cat) => (
              <option key={cat.id} value={cat.id}>
                {cat.name}
              </option>
            ))}
          </select>
          <button type="submit" className="btn btn-secondary">
            Search
          </button>
        </form>

        {loading ? (
          <p className="muted">Loading books...</p>
        ) : books.length === 0 ? (
          <p className="muted">No books found.</p>
        ) : (
          <>
            <div className="student-list">
              {books.map((book) => (
                <article key={book.id} className="student-card">
                  <div className="student-card-header">
                    <strong>{book.title}</strong>
                    <span
                      className={`badge ${book.available_copies > 0 ? "badge-available" : "badge-lost"}`}
                    >
                      {book.available_copies} / {book.total_copies} available
                    </span>
                  </div>
                  <div className="student-meta">
                    <span>
                      <strong>Authors:</strong>{" "}
                      {book.authors.length > 0
                        ? book.authors.map((a) => a.name).join(", ")
                        : "—"}
                    </span>
                    <span>
                      <strong>Category:</strong> {book.category?.name || "—"}
                    </span>
                    <span>
                      <strong>ISBN:</strong> {book.isbn || "—"}
                      {book.publication_year ? ` · ${book.publication_year}` : ""}
                    </span>
                  </div>
                  <div className="button-row">
                    <Link to={`/books/${book.id}`} className="btn btn-secondary btn-sm">
                      View details
                    </Link>
                  </div>
                </article>
              ))}
            </div>

            <div className="pagination">
              <span className="muted">
                Page {page} of {totalPages} ({count} total)
              </span>
              <div className="button-row">
                <button
                  type="button"
                  className="btn btn-secondary btn-sm"
                  disabled={!hasPrev}
                  onClick={() => goToPage(page - 1)}
                >
                  Previous
                </button>
                <button
                  type="button"
                  className="btn btn-secondary btn-sm"
                  disabled={!hasNext}
                  onClick={() => goToPage(page + 1)}
                >
                  Next
                </button>
              </div>
            </div>
          </>
        )}
      </div>
    </section>
  );
}
