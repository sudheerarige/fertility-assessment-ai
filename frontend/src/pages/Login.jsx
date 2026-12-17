import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { ShieldCheck, Lock } from "lucide-react";
import PublicLayout from "../layouts/PublicLayout.jsx";
import { loginUser, registerUser, getErrorMessage } from "../services/api.js";
import { useAuth } from "../context/AuthContext.jsx";

export default function Login() {
  const navigate = useNavigate();
  const { signIn } = useAuth();
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({
    email: "",
    password: "",
    full_name: "",
    role: "clinician",
    consent_accepted: true,
    retention_days: 90,
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res =
        mode === "login"
          ? await loginUser({ email: form.email, password: form.password })
          : await registerUser(form);
      signIn(res.data.access_token, res.data.user);
      navigate("/dashboard");
    } catch (err) {
      setError(getErrorMessage(err, "Authentication failed."));
    } finally {
      setLoading(false);
    }
  };

  return (
    <PublicLayout>
      <div className="max-w-md mx-auto px-4 py-14">
        <div className="bg-surface rounded-2xl border border-line p-8 shadow-sm space-y-6">
          <div className="text-center space-y-2">
            <div className="w-12 h-12 rounded-2xl bg-subtle text-blue-600 dark:text-sky-400 flex items-center justify-center mx-auto">
              <Lock className="w-6 h-6" />
            </div>
            <h1 className="text-2xl font-bold text-ink">
              {mode === "login" ? "Clinician & Researcher Sign In" : "Create Secure Account"}
            </h1>
            <p className="text-xs text-soft">
              Protected by PBKDF2-SHA256 hashing, JWT tokens, and role-based privacy controls.
            </p>
          </div>

          <div className="grid grid-cols-2 rounded-xl bg-canvas p-1 border border-line text-xs font-semibold">
            <button
              type="button"
              onClick={() => { setMode("login"); setError(""); }}
              className={`py-2 rounded-lg transition-colors ${mode === "login" ? "bg-[#0B2545] text-white dark:bg-sky-500 dark:text-slate-950" : "text-soft"}`}
            >
              Sign In
            </button>
            <button
              type="button"
              onClick={() => { setMode("register"); setError(""); }}
              className={`py-2 rounded-lg transition-colors ${mode === "register" ? "bg-[#0B2545] text-white dark:bg-sky-500 dark:text-slate-950" : "text-soft"}`}
            >
              Register
            </button>
          </div>

          {error && (
            <div className="rounded-lg border border-rose-300 bg-rose-50 dark:bg-rose-950/40 dark:border-rose-800 px-3 py-2 text-xs text-rose-700 dark:text-rose-300">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === "register" && (
              <>
                <div>
                  <label className="text-xs font-semibold text-ink block mb-1">Full Name</label>
                  <input
                    type="text"
                    required
                    value={form.full_name}
                    onChange={(e) => setForm({ ...form, full_name: e.target.value })}
                    placeholder="Dr. Ananya Rao"
                    className="w-full rounded-lg border border-line bg-canvas px-3 py-2 text-sm text-ink"
                  />
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="text-xs font-semibold text-ink block mb-1">Role</label>
                    <select
                      value={form.role}
                      onChange={(e) => setForm({ ...form, role: e.target.value })}
                      className="w-full rounded-lg border border-line bg-canvas px-3 py-2 text-sm text-ink"
                    >
                      <option value="clinician">Clinician</option>
                      <option value="researcher">Researcher (Masked PII)</option>
                      <option value="admin">Admin</option>
                    </select>
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-ink block mb-1">Retention (days)</label>
                    <input
                      type="number"
                      min="1"
                      max="3650"
                      value={form.retention_days}
                      onChange={(e) => setForm({ ...form, retention_days: Number(e.target.value) })}
                      className="w-full rounded-lg border border-line bg-canvas px-3 py-2 text-sm text-ink"
                    />
                  </div>
                </div>
              </>
            )}

            <div>
              <label className="text-xs font-semibold text-ink block mb-1">Email</label>
              <input
                type="email"
                required
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
                placeholder="clinician@hospital.org"
                className="w-full rounded-lg border border-line bg-canvas px-3 py-2 text-sm text-ink"
              />
            </div>

            <div>
              <label className="text-xs font-semibold text-ink block mb-1">
                Password {mode === "register" && "(min 8 chars)"}
              </label>
              <input
                type="password"
                required
                minLength={8}
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
                className="w-full rounded-lg border border-line bg-canvas px-3 py-2 text-sm text-ink"
              />
            </div>

            {mode === "register" && (
              <label className="flex items-start gap-2 text-xs text-soft cursor-pointer">
                <input
                  type="checkbox"
                  checked={form.consent_accepted}
                  onChange={(e) => setForm({ ...form, consent_accepted: e.target.checked })}
                  className="mt-0.5"
                />
                <span>
                  I acknowledge this is a synthetic-cohort research prototype and consent to local
                  encrypted session &amp; assessment storage.
                </span>
              </label>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-xl bg-[#0B2545] hover:bg-blue-800 dark:bg-sky-500 dark:text-slate-950 text-white font-semibold py-2.5 text-sm transition-colors disabled:opacity-50"
            >
              {loading ? "Authenticating..." : mode === "login" ? "Sign In" : "Create Account"}
            </button>
          </form>

          <div className="flex items-center justify-center gap-1.5 text-[11px] text-soft">
            <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" />
            <span>Patient records are isolated per owner account unless Admin.</span>
          </div>
        </div>
      </div>
    </PublicLayout>
  );
}
