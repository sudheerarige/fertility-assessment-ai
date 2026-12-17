import { useState } from "react";
import { ShieldCheck, Sun, Moon } from "lucide-react";
import DashboardLayout from "../layouts/DashboardLayout.jsx";
import { useTheme } from "../context/ThemeContext.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { updatePrivacySettings, getErrorMessage } from "../services/api.js";

export default function Settings() {
  const { dark, toggleTheme } = useTheme();
  const { user, setUser } = useAuth();
  const [retentionDays, setRetentionDays] = useState(user?.retention_days || 90);
  const [consent, setConsent] = useState(Boolean(user?.consent_accepted));
  const [savedMsg, setSavedMsg] = useState("");
  const [error, setError] = useState("");

  const handleSave = async (e) => {
    e.preventDefault();
    setSavedMsg("");
    setError("");
    try {
      const res = await updatePrivacySettings({
        consent_accepted: consent,
        retention_days: Number(retentionDays),
      });
      setUser(res.data);
      setSavedMsg("Privacy and data retention preferences updated.");
    } catch (err) {
      setError(getErrorMessage(err, "Failed to update settings."));
    }
  };

  return (
    <DashboardLayout>
      <div>
        <h1 className="text-2xl font-extrabold text-ink">Privacy, Consent &amp; Display Settings</h1>
        <p className="text-sm text-soft">
          Configure appearance mode, research consent status, and local data retention policy.
        </p>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        <div className="bg-surface rounded-2xl border border-line p-6 space-y-4">
          <h2 className="text-base font-bold text-ink">Appearance</h2>
          <p className="text-xs text-soft">Switch between light clinical mode and dark workspace mode.</p>
          <button
            onClick={toggleTheme}
            className="inline-flex items-center gap-2 rounded-xl border border-line bg-canvas px-4 py-2.5 text-sm font-semibold text-ink hover:bg-subtle"
          >
            {dark ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-blue-600" />}
            Current Mode: {dark ? "Dark Mode" : "Light Mode"}
          </button>
        </div>

        <form onSubmit={handleSave} className="bg-surface rounded-2xl border border-line p-6 space-y-4">
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-5 h-5 text-emerald-600" />
            <h2 className="text-base font-bold text-ink">Data Privacy &amp; Retention</h2>
          </div>

          <div className="text-xs text-soft">
            Account: <strong className="text-ink">{user?.email}</strong> · Role:{" "}
            <strong className="text-ink capitalize">{user?.role}</strong>
          </div>

          <div>
            <label className="text-xs font-semibold text-ink block mb-1">Retention Window (Days)</label>
            <input
              type="number"
              min="1"
              max="3650"
              value={retentionDays}
              onChange={(e) => setRetentionDays(e.target.value)}
              className="w-full rounded-lg border border-line bg-canvas px-3 py-2 text-sm text-ink"
            />
          </div>

          <label className="flex items-start gap-2 text-xs text-soft">
            <input
              type="checkbox"
              checked={consent}
              onChange={(e) => setConsent(e.target.checked)}
              className="mt-0.5"
            />
            <span>Research prototype &amp; clinical decision-support consent acknowledged.</span>
          </label>

          {savedMsg && <p className="text-xs text-emerald-600 font-semibold">{savedMsg}</p>}
          {error && <p className="text-xs text-rose-600 font-semibold">{error}</p>}

          <button
            type="submit"
            className="rounded-xl bg-[#0B2545] hover:bg-blue-800 dark:bg-sky-500 dark:text-slate-950 text-white font-semibold px-4 py-2 text-sm"
          >
            Save Privacy Settings
          </button>
        </form>
      </div>
    </DashboardLayout>
  );
}
