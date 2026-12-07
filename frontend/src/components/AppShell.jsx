import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function AppShell() {
  const { user, signOut } = useAuth();
  const navigate = useNavigate();

  const logout = async () => {
    await signOut();
    navigate("/login");
  };

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <NavLink className="brand" to="/dashboard">Founder<span>Connect</span></NavLink>
        <nav className="nav-list" aria-label="Primary navigation">
          <NavLink to="/dashboard">Dashboard</NavLink>
          <NavLink to="/profile">My Profile</NavLink>
          <NavLink to="/founders">Find Founders</NavLink>
          <NavLink to="/email-studio">Email Studio</NavLink>
          <NavLink to="/outreach">Outreach</NavLink>
        </nav>
        <div className="sidebar-user">
          <div className="user-avatar">{user?.email?.charAt(0).toUpperCase() || "U"}</div>
          <div className="flex-grow-1 min-w-0">
            <div className="small text-muted">Signed in</div>
            <div className="text-truncate small">{user?.email}</div>
          </div>
          <button className="btn btn-sm btn-outline-secondary" type="button" onClick={logout}>Logout</button>
        </div>
      </aside>
      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
}
