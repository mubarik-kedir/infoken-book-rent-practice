import { Link } from "react-router-dom";
import { useAuth } from "../context/useAuth.js";

export default function HomePage() {
  const { user, loading } = useAuth();

  if (loading) {
    return <p className="muted">Loading...</p>;
  }

  if (!user) {
    return (
      <section className="card">
        <h2>INFOKEN Book Rent Management System</h2>
        <p className="muted">
          Sign in to access your account, or register as a student. New student accounts stay
          inactive until verified and activated by staff.
        </p>
        <div className="button-row">
          <Link to="/login" className="btn btn-primary">
            Login
          </Link>
          <Link to="/register" className="btn btn-secondary">
            Register as Student
          </Link>
        </div>
      </section>
    );
  }

  return (
    <section className="card">
      <h2>Welcome, {user.full_name || user.login_id}</h2>
      <div className="student-meta">
        <span>
          <strong>Login ID:</strong> {user.login_id}
        </span>
        <span>
          <strong>Role:</strong> {user.role}
        </span>
        {user.student_profile && (
          <>
            <span>
              <strong>University ID:</strong> {user.student_profile.university_id}
            </span>
            {user.student_profile.department && (
              <span>
                <strong>Department:</strong> {user.student_profile.department}
              </span>
            )}
            {user.student_profile.year && (
              <span>
                <strong>Year:</strong> {user.student_profile.year}
              </span>
            )}
          </>
        )}
      </div>

      <div className="button-row">
        <Link to="/books" className="btn btn-primary">
          Search books
        </Link>
        {user.role === "STUDENT" && (
          <Link to="/my/rentals" className="btn btn-secondary">
            My rentals
          </Link>
        )}
        {(user.role === "STAFF" || user.role === "ADMIN") && (
          <>
            <Link to="/rentals/new" className="btn btn-secondary">
              New rental
            </Link>
            <Link to="/manage/books" className="btn btn-secondary">
              Manage books
            </Link>
            <Link to="/students" className="btn btn-secondary">
              Manage students
            </Link>
          </>
        )}
        {user.role === "ADMIN" && (
          <>
            <Link to="/settings/rates" className="btn btn-secondary">
              Rate settings
            </Link>
            <Link to="/staff" className="btn btn-secondary">
              Add staff
            </Link>
          </>
        )}
        <Link to="/change-password" className="btn btn-secondary">
          Change password
        </Link>
      </div>
    </section>
  );
}
