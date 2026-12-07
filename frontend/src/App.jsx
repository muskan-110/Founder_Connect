import { Navigate, Route, Routes } from "react-router-dom";
import AppShell from "./components/AppShell";
import AuthPage from "./pages/AuthPage";
import DashboardPage from "./pages/DashboardPage";
import ProfilePage from "./pages/ProfilePage";
import FoundersPage from "./pages/FoundersPage";
import EmailStudioPage from "./pages/EmailStudioPage";
import OutreachPage from "./pages/OutreachPage";
import { useAuth } from "./context/AuthContext";

function ProtectedRoute({ children }) {
  const { session, loading } = useAuth();
  if (loading) return <div className="state-view"><div className="spinner-border text-primary" /></div>;
  return session ? children : <Navigate to="/login" replace />;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<AuthPage mode="login" />} />
      <Route path="/register" element={<AuthPage mode="register" />} />
      <Route element={<ProtectedRoute><AppShell /></ProtectedRoute>}>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/profile" element={<ProfilePage />} />
        <Route path="/founders" element={<FoundersPage />} />
        <Route path="/email-studio" element={<EmailStudioPage />} />
        <Route path="/outreach" element={<OutreachPage />} />
      </Route>
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
}
