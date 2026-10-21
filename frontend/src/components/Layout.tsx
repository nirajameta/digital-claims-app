import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

export default function Layout() {
  const { user, logout } = useAuth();

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-mark">HM</span>
          <div>
            <strong>Harbor Mutual</strong>
            <p>Policyholder portal</p>
          </div>
        </div>
        <nav>
          <NavLink to="/" end>
            Task list
          </NavLink>
          <NavLink to="/claims/new">Submit claim</NavLink>
          <NavLink to="/claims">My claims</NavLink>
        </nav>
        <div className="sidebar-user">
          <p>{user?.full_name}</p>
          <small>{user?.email}</small>
          <button type="button" className="ghost" onClick={logout}>
            Sign out
          </button>
        </div>
      </aside>
      <main className="content">
        <Outlet />
      </main>
    </div>
  );
}
