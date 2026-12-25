import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  createBook,
  createCategory,
  listBooks,
  listCategories,
  updateBook,
} from "../api/books.js";

const EMPTY_BOOK_FORM = {
  title: "",
  category_id: "",
  isbn: "",
  publisher: "",
  publication_year: "",
  authors: "",
};

function parseAuthorsInput(raw) {
  return raw
    .split(",")
    .map((part) => part.trim())
    .filter(Boolean);
}

export default function ManageBooksPage() {
  const [categories, setCategories] = useState([]);
  const [newCategoryName, setNewCategoryName] = useState("");
  const [books, setBooks] = useState([]);
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [count, setCount] = useState(0);
  const [hasNext, setHasNext] = useState(false);
  const [hasPrev, setHasPrev] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [showBookForm, setShowBookForm] = useState(false);
  const [bookForm, setBookForm] = useState(EMPTY_BOOK_FORM);
  const [savingBook, setSavingBook] = useState(false);

  const [editingId, setEditingId] = useState(null);
  const [editForm, setEditForm] = useState(EMPTY_BOOK_FORM);

  const loadCategories = useCallback(async () => {
    const data = await listCategories();
    setCategories(data);
    return data;
  }, []);

  const loadBooks = useCallback(async (searchValue, pageNumber) => {
    setLoading(true);
    try {
      const data = await listBooks({ search: searchValue, page: pageNumber, pageSize: 10 });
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
    loadCategories().catch((err) => setError(err.message || "Could not load categories."));
    loadBooks("", 1);
  }, [loadCategories, loadBooks]);

  async function handleAddCategory(event) {
    event.preventDefault();
    setError("");
    setNotice("");
    try {
      const created = await createCategory({ name: newCategoryName });
      setNotice(`Added category "${created.name}".`);
      setNewCategoryName("");
      await loadCategories();
    } catch (err) {
      setError(err.message || "Could not add category.");
    }
  }

  function handleBookField(event) {
    const { name, value } = event.target;
    setBookForm((prev) => ({ ...prev, [name]: value }));
  }

  async function handleCreateBook(event) {
    event.preventDefault();
    setError("");
    setNotice("");
    setSavingBook(true);
    try {
      const payload = {
        title: bookForm.title,
        category_id: Number(bookForm.category_id),
        isbn: bookForm.isbn,
        publisher: bookForm.publisher,
        authors: parseAuthorsInput(bookForm.authors),
      };
      if (bookForm.publication_year !== "") {
        payload.publication_year = Number(bookForm.publication_year);
      }
      const created = await createBook(payload);
      setNotice(`Added book "${created.title}".`);
      setBookForm(EMPTY_BOOK_FORM);
      setShowBookForm(false);
      await loadBooks(search, 1);
      setPage(1);
    } catch (err) {
      setError(err.message || "Could not create book.");
    } finally {
      setSavingBook(false);
    }
  }

  function startEditBook(book) {
    setError("");
    setNotice("");
    setEditingId(book.id);
    setEditForm({
      title: book.title || "",
      category_id: book.category?.id ? String(book.category.id) : "",
      isbn: book.isbn || "",
      publisher: book.publisher || "",
      publication_year: book.publication_year ? String(book.publication_year) : "",
      authors: (book.authors || []).map((a) => a.name).join(", "),
    });
  }

  function handleEditField(event) {
    const { name, value } = event.target;
    setEditForm((prev) => ({ ...prev, [name]: value }));
  }

  async function handleSaveEdit(event) {
    event.preventDefault();
    setError("");
    setNotice("");
    try {
      const payload = {
        title: editForm.title,
        category_id: Number(editForm.category_id),
        isbn: editForm.isbn,
        publisher: editForm.publisher,
        publication_year: editForm.publication_year === "" ? null : Number(editForm.publication_year),
        authors: parseAuthorsInput(editForm.authors),
      };
      const updated = await updateBook(editingId, payload);
      setNotice(`Updated book "${updated.title}".`);
      setEditingId(null);
      await loadBooks(search, page);
    } catch (err) {
      setError(err.message || "Could not update book.");
    }
  }

  function handleSearchSubmit(event) {
    event.preventDefault();
    setPage(1);
    loadBooks(search, 1);
  }

  const totalPages = Math.max(1, Math.ceil(count / 10));

  return (
    <section>
      <div className="section-header">
        <h2>Manage books</h2>
        <button
          type="button"
          className="btn btn-primary btn-sm"
          onClick={() => setShowBookForm((prev) => !prev)}
        >
          {showBookForm ? "Close form" : "Add book"}
        </button>
      </div>

      {error && <p className="alert alert-error">{error}</p>}
      {notice && <p className="alert alert-success">{notice}</p>}

      <div className="card">
        <h3>Categories</h3>
        <form className="toolbar" onSubmit={handleAddCategory}>
          <input
            type="text"
            aria-label="New category name"
            placeholder="New category name"
            value={newCategoryName}
            onChange={(e) => setNewCategoryName(e.target.value)}
            required
          />
          <button type="submit" className="btn btn-secondary btn-sm">
            Add category
          </button>
        </form>
        {categories.length === 0 ? (
          <p className="muted">No categories yet. Add one before creating books.</p>
        ) : (
          <div className="tag-row">
            {categories.map((cat) => (
              <span key={cat.id} className="tag">
                {cat.name}
              </span>
            ))}
          </div>
        )}
      </div>

      {showBookForm && (
        <div className="card">
          <h3>Add book</h3>
          <form className="form-grid" onSubmit={handleCreateBook}>
            <div className="form-two-col">
              <div className="field">
                <label htmlFor="book_title">Title *</label>
                <input
                  id="book_title"
                  name="title"
                  type="text"
                  value={bookForm.title}
                  onChange={handleBookField}
                  required
                />
              </div>
              <div className="field">
                <label htmlFor="book_category">Category *</label>
                <select
                  id="book_category"
                  name="category_id"
                  value={bookForm.category_id}
                  onChange={handleBookField}
                  required
                >
                  <option value="">Select category</option>
                  {categories.map((cat) => (
                    <option key={cat.id} value={cat.id}>
                      {cat.name}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="field">
              <label htmlFor="book_authors">Authors (comma-separated)</label>
              <input
                id="book_authors"
                name="authors"
                type="text"
                placeholder="e.g. Robert C. Martin, Martin Fowler"
                value={bookForm.authors}
                onChange={handleBookField}
              />
            </div>

            <div className="form-two-col">
              <div className="field">
                <label htmlFor="book_isbn">ISBN</label>
                <input
                  id="book_isbn"
                  name="isbn"
                  type="text"
                  value={bookForm.isbn}
                  onChange={handleBookField}
                />
              </div>
              <div className="field">
                <label htmlFor="book_year">Publication year</label>
                <input
                  id="book_year"
                  name="publication_year"
                  type="number"
                  min="1400"
                  max="2100"
                  value={bookForm.publication_year}
                  onChange={handleBookField}
                />
              </div>
            </div>

            <div className="field">
              <label htmlFor="book_publisher">Publisher</label>
              <input
                id="book_publisher"
                name="publisher"
                type="text"
                value={bookForm.publisher}
                onChange={handleBookField}
              />
            </div>

            <div className="button-row">
              <button type="submit" className="btn btn-primary" disabled={savingBook}>
                {savingBook ? "Saving..." : "Create book"}
              </button>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => setShowBookForm(false)}
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}

      <div className="card">
        <form className="toolbar" onSubmit={handleSearchSubmit}>
          <input
            type="search"
            aria-label="Search books to manage"
            placeholder="Search by title, author, ISBN, or category"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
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
                  {editingId === book.id ? (
                    <form className="form-grid" onSubmit={handleSaveEdit}>
                      <div className="form-two-col">
                        <div className="field">
                          <label htmlFor={`edit_title_${book.id}`}>Title</label>
                          <input
                            id={`edit_title_${book.id}`}
                            name="title"
                            type="text"
                            value={editForm.title}
                            onChange={handleEditField}
                            required
                          />
                        </div>
                        <div className="field">
                          <label htmlFor={`edit_cat_${book.id}`}>Category</label>
                          <select
                            id={`edit_cat_${book.id}`}
                            name="category_id"
                            value={editForm.category_id}
                            onChange={handleEditField}
                            required
                          >
                            {categories.map((cat) => (
                              <option key={cat.id} value={cat.id}>
                                {cat.name}
                              </option>
                            ))}
                          </select>
                        </div>
                      </div>

                      <div className="field">
                        <label htmlFor={`edit_authors_${book.id}`}>Authors (comma-separated)</label>
                        <input
                          id={`edit_authors_${book.id}`}
                          name="authors"
                          type="text"
                          value={editForm.authors}
                          onChange={handleEditField}
                        />
                      </div>

                      <div className="form-two-col">
                        <div className="field">
                          <label htmlFor={`edit_isbn_${book.id}`}>ISBN</label>
                          <input
                            id={`edit_isbn_${book.id}`}
                            name="isbn"
                            type="text"
                            value={editForm.isbn}
                            onChange={handleEditField}
                          />
                        </div>
                        <div className="field">
                          <label htmlFor={`edit_year_${book.id}`}>Publication year</label>
                          <input
                            id={`edit_year_${book.id}`}
                            name="publication_year"
                            type="number"
                            min="1400"
                            max="2100"
                            value={editForm.publication_year}
                            onChange={handleEditField}
                          />
                        </div>
                      </div>

                      <div className="field">
                        <label htmlFor={`edit_pub_${book.id}`}>Publisher</label>
                        <input
                          id={`edit_pub_${book.id}`}
                          name="publisher"
                          type="text"
                          value={editForm.publisher}
                          onChange={handleEditField}
                        />
                      </div>

                      <div className="button-row">
                        <button type="submit" className="btn btn-primary btn-sm">
                          Save
                        </button>
                        <button
                          type="button"
                          className="btn btn-secondary btn-sm"
                          onClick={() => setEditingId(null)}
                        >
                          Cancel
                        </button>
                      </div>
                    </form>
                  ) : (
                    <>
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
                          <strong>Category:</strong> {book.category?.name || "—"} ·{" "}
                          <strong>ISBN:</strong> {book.isbn || "—"}
                        </span>
                      </div>
                      <div className="button-row">
                        <Link to={`/books/${book.id}`} className="btn btn-primary btn-sm">
                          Manage copies
                        </Link>
                        <button
                          type="button"
                          className="btn btn-secondary btn-sm"
                          onClick={() => startEditBook(book)}
                        >
                          Edit book
                        </button>
                      </div>
                    </>
                  )}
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
                  onClick={() => {
                    const next = page - 1;
                    setPage(next);
                    loadBooks(search, next);
                  }}
                >
                  Previous
                </button>
                <button
                  type="button"
                  className="btn btn-secondary btn-sm"
                  disabled={!hasNext}
                  onClick={() => {
                    const next = page + 1;
                    setPage(next);
                    loadBooks(search, next);
                  }}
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
