import { Link, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/useAuth.js";

export default function Layout({ children }) {
  const { user, loading, logout } = useAuth();
  const navigate = useNavigate();

  async function handleLogout() {
    await logout();
    navigate("/login");
  }

  return (
    <div className="layout">
      <header className="layout-header">
        <div className="header-inner">
          <div className="brand-row">
            <Link to="/" className="brand-link">
              INFOKEN Book Rent
            </Link>
            {user && (
              <span className={`badge badge-${user.role.toLowerCase()}`}>
                {user.role}
              </span>
            )}
          </div>

          <nav className="nav-menu" aria-label="Main navigation">
            <NavLink to="/" end className="nav-link">
              Home
            </NavLink>

            {!loading && !user && (
              <>
                <NavLink to="/login" className="nav-link">
                  Login
                </NavLink>
                <NavLink to="/register" className="nav-link">
                  Register
                </NavLink>
              </>
            )}

            {!loading && user && (
              <NavLink to="/books" className="nav-link">
                Books
              </NavLink>
            )}

            {!loading && user && user.role === "STUDENT" && (
              <NavLink to="/my/rentals" className="nav-link">
                My rentals
              </NavLink>
            )}

            {!loading && user && (user.role === "STAFF" || user.role === "ADMIN") && (
              <>
                <NavLink to="/rentals/new" className="nav-link">
                  New rental
                </NavLink>
                <NavLink to="/manage/books" className="nav-link">
                  Manage books
                </NavLink>
                <NavLink to="/students" className="nav-link">
                  Manage students
                </NavLink>
              </>
            )}

            {!loading && user && user.role === "ADMIN" && (
              <>
                <NavLink to="/settings/rates" className="nav-link">
                  Rate settings
                </NavLink>
                <NavLink to="/staff" className="nav-link">
                  Add staff
                </NavLink>
              </>
            )}

            {!loading && user && (
              <>
                <NavLink to="/change-password" className="nav-link">
                  Change password
                </NavLink>
                <button type="button" className="btn btn-secondary btn-sm" onClick={handleLogout}>
                  Logout
                </button>
              </>
            )}
          </nav>
        </div>
      </header>
      <main className="layout-main">{children}</main>
    </div>
  );
}
