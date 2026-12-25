import { useCallback, useEffect, useState } from "react";
import {
  activateStudent,
  createStudent,
  listStudents,
  updateStudent,
} from "../api/students.js";

const EMPTY_CREATE_FORM = {
  university_id: "",
  login_id: "",
  full_name: "",
  phone: "",
  email: "",
  department: "",
  year: "",
  password: "",
  is_active: true,
};

export default function ManageStudentsPage() {
  const [students, setStudents] = useState([]);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [showAddForm, setShowAddForm] = useState(false);
  const [createForm, setCreateForm] = useState(EMPTY_CREATE_FORM);
  const [creating, setCreating] = useState(false);

  const [editingId, setEditingId] = useState(null);
  const [editForm, setEditForm] = useState({});
  const [savingEdit, setSavingEdit] = useState(false);

  const loadStudents = useCallback(async (searchValue, activeValue) => {
    setLoading(true);
    setError("");
    try {
      const data = await listStudents({ search: searchValue, isActive: activeValue });
      setStudents(data);
    } catch (err) {
      setError(err.message || "Could not load students.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadStudents("", "");
  }, [loadStudents]);

  function handleSearchSubmit(event) {
    event.preventDefault();
    loadStudents(search, statusFilter);
  }

  function handleStatusChange(event) {
    const next = event.target.value;
    setStatusFilter(next);
    loadStudents(search, next);
  }

  function handleCreateField(event) {
    const { name, type, checked, value } = event.target;
    setCreateForm((prev) => ({
      ...prev,
      [name]: type === "checkbox" ? checked : value,
    }));
  }

  async function handleCreateSubmit(event) {
    event.preventDefault();
    setError("");
    setNotice("");
    setCreating(true);
    try {
      const payload = {
        university_id: createForm.university_id,
        login_id: createForm.login_id,
        full_name: createForm.full_name,
        phone: createForm.phone,
        email: createForm.email,
        department: createForm.department,
        password: createForm.password,
        is_active: createForm.is_active,
      };
      if (createForm.year !== "") {
        payload.year = Number(createForm.year);
      }
      const created = await createStudent(payload);
      setNotice(`Added student ${created.login_id}.`);
      setCreateForm(EMPTY_CREATE_FORM);
      setShowAddForm(false);
      await loadStudents(search, statusFilter);
    } catch (err) {
      setError(err.message || "Could not add student.");
    } finally {
      setCreating(false);
    }
  }

  function startEdit(student) {
    setNotice("");
    setError("");
    setEditingId(student.id);
    setEditForm({
      university_id: student.student_profile?.university_id || "",
      login_id: student.login_id || "",
      full_name: student.full_name || "",
      phone: student.phone || "",
      email: student.email || "",
      department: student.student_profile?.department || "",
      year: student.student_profile?.year ?? "",
      is_active: Boolean(student.is_active),
    });
  }

  function handleEditField(event) {
    const { name, type, checked, value } = event.target;
    setEditForm((prev) => ({
      ...prev,
      [name]: type === "checkbox" ? checked : value,
    }));
  }

  async function handleEditSubmit(event) {
    event.preventDefault();
    setError("");
    setNotice("");
    setSavingEdit(true);
    try {
      const payload = {
        university_id: editForm.university_id,
        login_id: editForm.login_id,
        full_name: editForm.full_name,
        phone: editForm.phone,
        email: editForm.email,
        department: editForm.department,
        year: editForm.year === "" ? null : Number(editForm.year),
        is_active: editForm.is_active,
      };
      const updated = await updateStudent(editingId, payload);
      setNotice(`Updated student ${updated.login_id}.`);
      setEditingId(null);
      await loadStudents(search, statusFilter);
    } catch (err) {
      setError(err.message || "Could not update student.");
    } finally {
      setSavingEdit(false);
    }
  }

  async function handleActivate(student) {
    setError("");
    setNotice("");
    try {
      const updated = await activateStudent(student.id);
      setNotice(`Activated student ${updated.login_id}.`);
      await loadStudents(search, statusFilter);
    } catch (err) {
      setError(err.message || "Could not activate student.");
    }
  }

  return (
    <section>
      <div className="section-header">
        <h2>Manage students</h2>
        <button
          type="button"
          className="btn btn-primary btn-sm"
          onClick={() => setShowAddForm((prev) => !prev)}
        >
          {showAddForm ? "Close form" : "Add student"}
        </button>
      </div>

      {error && <p className="alert alert-error">{error}</p>}
      {notice && <p className="alert alert-success">{notice}</p>}

      {showAddForm && (
        <div className="card">
          <h3>Add student</h3>
          <form className="form-grid" onSubmit={handleCreateSubmit}>
            <div className="form-two-col">
              <div className="field">
                <label htmlFor="create_university_id">University ID *</label>
                <input
                  id="create_university_id"
                  name="university_id"
                  type="text"
                  placeholder="e.g. UGR/2345/15"
                  value={createForm.university_id}
                  onChange={handleCreateField}
                  required
                />
              </div>
              <div className="field">
                <label htmlFor="create_login_id">Login ID (optional)</label>
                <input
                  id="create_login_id"
                  name="login_id"
                  type="text"
                  placeholder="Defaults to University ID"
                  value={createForm.login_id}
                  onChange={handleCreateField}
                />
              </div>
            </div>

            <div className="form-two-col">
              <div className="field">
                <label htmlFor="create_full_name">Full name *</label>
                <input
                  id="create_full_name"
                  name="full_name"
                  type="text"
                  value={createForm.full_name}
                  onChange={handleCreateField}
                  required
                />
              </div>
              <div className="field">
                <label htmlFor="create_password">Temporary password *</label>
                <input
                  id="create_password"
                  name="password"
                  type="password"
                  value={createForm.password}
                  onChange={handleCreateField}
                  required
                />
              </div>
            </div>

            <div className="form-two-col">
              <div className="field">
                <label htmlFor="create_phone">Phone</label>
                <input
                  id="create_phone"
                  name="phone"
                  type="text"
                  value={createForm.phone}
                  onChange={handleCreateField}
                />
              </div>
              <div className="field">
                <label htmlFor="create_email">Email</label>
                <input
                  id="create_email"
                  name="email"
                  type="email"
                  value={createForm.email}
                  onChange={handleCreateField}
                />
              </div>
            </div>

            <div className="form-two-col">
              <div className="field">
                <label htmlFor="create_department">Department</label>
                <input
                  id="create_department"
                  name="department"
                  type="text"
                  value={createForm.department}
                  onChange={handleCreateField}
                />
              </div>
              <div className="field">
                <label htmlFor="create_year">Year</label>
                <input
                  id="create_year"
                  name="year"
                  type="number"
                  min="1"
                  max="10"
                  value={createForm.year}
                  onChange={handleCreateField}
                />
              </div>
            </div>

            <label className="checkbox-row">
              <input
                name="is_active"
                type="checkbox"
                checked={createForm.is_active}
                onChange={handleCreateField}
              />
              Activate immediately
            </label>

            <div className="button-row">
              <button type="submit" className="btn btn-primary" disabled={creating}>
                {creating ? "Saving..." : "Create student"}
              </button>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => setShowAddForm(false)}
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
            aria-label="Search students"
            placeholder="Search by ID, name, department, phone, or email"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <select aria-label="Filter by status" value={statusFilter} onChange={handleStatusChange}>
            <option value="">All statuses</option>
            <option value="false">Inactive / Pending</option>
            <option value="true">Active</option>
          </select>
          <button type="submit" className="btn btn-secondary">
            Search
          </button>
        </form>

        {loading ? (
          <p className="muted">Loading students...</p>
        ) : students.length === 0 ? (
          <p className="muted">No students found.</p>
        ) : (
          <div className="student-list">
            {students.map((student) => (
              <article key={student.id} className="student-card">
                {editingId === student.id ? (
                  <form className="form-grid" onSubmit={handleEditSubmit}>
                    <div className="form-two-col">
                      <div className="field">
                        <label htmlFor={`edit_uni_${student.id}`}>University ID</label>
                        <input
                          id={`edit_uni_${student.id}`}
                          name="university_id"
                          type="text"
                          value={editForm.university_id}
                          onChange={handleEditField}
                          required
                        />
                      </div>
                      <div className="field">
                        <label htmlFor={`edit_login_${student.id}`}>Login ID</label>
                        <input
                          id={`edit_login_${student.id}`}
                          name="login_id"
                          type="text"
                          value={editForm.login_id}
                          onChange={handleEditField}
                          required
                        />
                      </div>
                    </div>

                    <div className="form-two-col">
                      <div className="field">
                        <label htmlFor={`edit_name_${student.id}`}>Full name</label>
                        <input
                          id={`edit_name_${student.id}`}
                          name="full_name"
                          type="text"
                          value={editForm.full_name}
                          onChange={handleEditField}
                        />
                      </div>
                      <div className="field">
                        <label htmlFor={`edit_phone_${student.id}`}>Phone</label>
                        <input
                          id={`edit_phone_${student.id}`}
                          name="phone"
                          type="text"
                          value={editForm.phone}
                          onChange={handleEditField}
                        />
                      </div>
                    </div>

                    <div className="form-two-col">
                      <div className="field">
                        <label htmlFor={`edit_email_${student.id}`}>Email</label>
                        <input
                          id={`edit_email_${student.id}`}
                          name="email"
                          type="email"
                          value={editForm.email}
                          onChange={handleEditField}
                        />
                      </div>
                      <div className="field">
                        <label htmlFor={`edit_dept_${student.id}`}>Department</label>
                        <input
                          id={`edit_dept_${student.id}`}
                          name="department"
                          type="text"
                          value={editForm.department}
                          onChange={handleEditField}
                        />
                      </div>
                    </div>

                    <div className="form-two-col">
                      <div className="field">
                        <label htmlFor={`edit_year_${student.id}`}>Year</label>
                        <input
                          id={`edit_year_${student.id}`}
                          name="year"
                          type="number"
                          min="1"
                          max="10"
                          value={editForm.year}
                          onChange={handleEditField}
                        />
                      </div>
                      <label className="checkbox-row">
                        <input
                          name="is_active"
                          type="checkbox"
                          checked={editForm.is_active}
                          onChange={handleEditField}
                        />
                        Active account
                      </label>
                    </div>

                    <div className="button-row">
                      <button type="submit" className="btn btn-primary btn-sm" disabled={savingEdit}>
                        {savingEdit ? "Saving..." : "Save"}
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
                      <strong>{student.full_name || student.login_id}</strong>
                      <span
                        className={`badge ${student.is_active ? "badge-active" : "badge-inactive"}`}
                      >
                        {student.is_active ? "Active" : "Inactive"}
                      </span>
                    </div>
                    <div className="student-meta">
                      <span>
                        <strong>Login ID:</strong> {student.login_id}
                      </span>
                      <span>
                        <strong>University ID:</strong>{" "}
                        {student.student_profile?.university_id || "—"}
                      </span>
                      <span>
                        <strong>Department:</strong>{" "}
                        {student.student_profile?.department || "—"}
                        {student.student_profile?.year ? ` (Year ${student.student_profile.year})` : ""}
                      </span>
                      {(student.phone || student.email) && (
                        <span>
                          {student.phone || "—"} · {student.email || "—"}
                        </span>
                      )}
                    </div>
                    <div className="button-row">
                      {!student.is_active && (
                        <button
                          type="button"
                          className="btn btn-success btn-sm"
                          onClick={() => handleActivate(student)}
                        >
                          Activate
                        </button>
                      )}
                      <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        onClick={() => startEdit(student)}
                      >
                        Edit
                      </button>
                    </div>
                  </>
                )}
              </article>
            ))}
          </div>
        )}
      </div>
    </section>
  );
}
