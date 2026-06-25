import { Navigate, NavLink, Route, Routes } from "react-router-dom";
import { useAuth } from "./context/AuthContext";
import LoginPage from "./pages/LoginPage";
import DatasetsPage from "./pages/DatasetsPage";
import QueryPage from "./pages/QueryPage";
import PivotPage from "./pages/PivotPage";
import DashboardsPage from "./pages/DashboardsPage";
import MaterializedViewsPage from "./pages/MaterializedViewsPage";
import "./App.css";

const navItems = [
  { to: "/datasets", label: "Datasets" },
  { to: "/query", label: "SQL Workbook" },
  { to: "/pivot", label: "Pivot" },
  { to: "/dashboards", label: "Dashboards" },
  { to: "/materialized-views", label: "Materialized Views" },
];

function AppShell() {
  const { user, logout } = useAuth();
  return (
    <div className="app">
      <aside className="sidebar">
        <div className="sidebar-brand">
          <span className="brand-icon">Σ</span>
          <div>
            <h1>Mini Sigma</h1>
            <p>Analytics Workbook</p>
          </div>
        </div>
        <nav>
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-footer">
          <div className="user-chip">{user?.name}</div>
          <button className="btn btn-secondary btn-sm" onClick={logout}>
            Sign out
          </button>
          <a href="http://localhost:8002/docs" target="_blank" rel="noreferrer" className="api-link">
            API Docs ↗
          </a>
        </div>
      </aside>
      <main className="main-content">
        <Routes>
          <Route path="/" element={<Navigate to="/datasets" replace />} />
          <Route path="/datasets" element={<DatasetsPage />} />
          <Route path="/query" element={<QueryPage />} />
          <Route path="/pivot" element={<PivotPage />} />
          <Route path="/dashboards" element={<DashboardsPage />} />
          <Route path="/materialized-views" element={<MaterializedViewsPage />} />
        </Routes>
      </main>
    </div>
  );
}

export default function App() {
  const { user, loading } = useAuth();
  if (loading) return <div className="loading-page">Loading...</div>;
  if (!user) return <LoginPage />;
  return <AppShell />;
}
