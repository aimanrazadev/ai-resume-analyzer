import { Navigate, Route, Routes, useLocation, useNavigate } from "react-router-dom";
import RecruiterApp from "./recruiter-ui/RecruiterApp";
import CandidateApp from "./candidate-ui/CandidateApp";
import LoginSignup from "./auth/LoginSignup";
import ApplicationDetailsPage from "./components/ApplicationDetailsPage";
import { useAuth } from "./shared/auth/useAuth";

// Protects private routes and redirects users who lack the required session or role.
function RequireAuth({ user, role, allowedRole, children }) {
  const location = useLocation();

  if (!user) return <Navigate to="/" replace state={{ from: location }} />;

  if (allowedRole && role !== allowedRole) {
    const dest = role === "candidate" ? "/candidate" : "/recruiter";
    return <Navigate to={dest} replace />;
  }

  return children;
}

// Defines the application routes and coordinates authentication redirects.
export default function App() {
  const navigate = useNavigate();
  const { user, role, login, logout } = useAuth();

  // Stores the authenticated user and redirects to the correct role dashboard.
  const handleLoginSuccess = (nextUser) => {
    login(nextUser);
    const nextRole = nextUser?.role || nextUser?.userType;
    navigate(nextRole === "candidate" ? "/candidate" : "/recruiter", { replace: true });
  };

  // Clears the active session and returns the user to the login page.
  const handleLogout = () => {
    logout();
    navigate("/", { replace: true });
  };

  return (
    <Routes>
      <Route
        path="/"
        element={user ? <Navigate to={role === "candidate" ? "/candidate" : "/recruiter"} replace /> : <LoginSignup onLoginSuccess={handleLoginSuccess} />}
      />

      <Route
        path="/recruiter/*"
        element={
          <RequireAuth user={user} role={role} allowedRole="recruiter">
            <RecruiterApp onLogout={handleLogout} />
          </RequireAuth>
        }
      />

      <Route
        path="/candidate/*"
        element={
          <RequireAuth user={user} role={role} allowedRole="candidate">
            <CandidateApp onLogout={handleLogout} />
          </RequireAuth>
        }
      />

      {/* Shared application details page (candidate + recruiter) */}
      <Route
        path="/applications/:applicationId"
        element={
          <RequireAuth user={user} role={role}>
            <ApplicationDetailsPage />
          </RequireAuth>
        }
      />

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

