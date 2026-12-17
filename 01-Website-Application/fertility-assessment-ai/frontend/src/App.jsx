import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { ThemeProvider } from "./context/ThemeContext.jsx";
import { AuthProvider, useAuth } from "./context/AuthContext.jsx";
import Home from "./pages/Home.jsx";
import About from "./pages/About.jsx";
import Login from "./pages/Login.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import FemaleAssessment from "./pages/FemaleAssessment.jsx";
import MaleAssessment from "./pages/MaleAssessment.jsx";
import CoupleAssessment from "./pages/CoupleAssessment.jsx";
import AssessmentResults from "./pages/AssessmentResults.jsx";
import ExplainableAI from "./pages/ExplainableAI.jsx";
import HistoryReports from "./pages/HistoryReports.jsx";
import Settings from "./pages/Settings.jsx";

function ProtectedRoute({ children }) {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-canvas text-soft text-sm">
        Verifying secure session...
      </div>
    );
  }
  if (!user) return <Navigate to="/login" replace />;
  return children;
}

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/about" element={<About />} />
            <Route path="/login" element={<Login />} />

            <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
            <Route path="/assess/female" element={<ProtectedRoute><FemaleAssessment /></ProtectedRoute>} />
            <Route path="/assess/male" element={<ProtectedRoute><MaleAssessment /></ProtectedRoute>} />
            <Route path="/assess/couple" element={<ProtectedRoute><CoupleAssessment /></ProtectedRoute>} />
            <Route path="/results/:id" element={<ProtectedRoute><AssessmentResults /></ProtectedRoute>} />
            <Route path="/xai" element={<ProtectedRoute><ExplainableAI /></ProtectedRoute>} />
            <Route path="/history" element={<ProtectedRoute><HistoryReports /></ProtectedRoute>} />
            <Route path="/settings" element={<ProtectedRoute><Settings /></ProtectedRoute>} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
}
