import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell,
} from "recharts";
import {
  Activity, Users, Sparkles, UserCheck, Database, ArrowRight, Eye,
} from "lucide-react";
import DashboardLayout from "../layouts/DashboardLayout.jsx";
import { getDashboardSummary, seedSampleAssessments, getErrorMessage } from "../services/api.js";

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [seeding, setSeeding] = useState(false);
  const [error, setError] = useState("");

  const load = () => {
    setLoading(true);
    getDashboardSummary()
      .then((res) => setData(res.data))
      .catch((err) => setError(getErrorMessage(err, "Failed to load dashboard.")))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleSeedSamples = async () => {
    setSeeding(true);
    setError("");
    try {
      await seedSampleAssessments();
      load();
    } catch (err) {
      setError(getErrorMessage(err, "Could not seed synthetic sample records."));
    } finally {
      setSeeding(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-ink">Fertility Assessment Dashboard</h1>
          <p className="text-sm text-soft">
            Overview across Female, Male, and Couple-Level clinical assessments
          </p>
        </div>

        <div className="flex flex-wrap gap-2.5">
          <button
            onClick={handleSeedSamples}
            disabled={seeding}
            className="inline-flex items-center gap-1.5 rounded-xl border border-line bg-surface hover:bg-subtle px-3.5 py-2 text-xs font-semibold text-ink disabled:opacity-50"
          >
            <Database className="w-3.5 h-3.5 text-indigo-600" />
            {seeding ? "Loading Samples..." : "Load Synthetic Demo Samples"}
          </button>
          <Link
            to="/assess/couple"
            className="inline-flex items-center gap-1.5 rounded-xl bg-[#0B2545] hover:bg-blue-800 dark:bg-sky-500 dark:text-slate-950 text-white px-4 py-2 text-xs font-semibold"
          >
            New Couple Assessment <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      </div>

      {error && (
        <div className="rounded-xl border border-rose-200 bg-rose-50 dark:bg-rose-950/30 p-3 text-sm text-rose-700 dark:text-rose-300">
          {error}
        </div>
      )}

      {data?.system_status && (
        <div className="rounded-xl border border-indigo-200 dark:border-indigo-800 bg-indigo-50/70 dark:bg-indigo-950/30 px-4 py-3 text-xs flex flex-wrap items-center justify-between gap-2">
          <span className="text-indigo-900 dark:text-indigo-200 font-medium">
            <strong>Prototype Status:</strong> {data.system_status.prototype_notice}
          </span>
          <span className="font-semibold text-indigo-700 dark:text-indigo-300">
            CNN Imaging: {data.system_status.cnn_status?.cnn_available ? "Active" : "Unavailable (cnn_model.h5 not loaded)"}
          </span>
        </div>
      )}

      {loading ? (
        <p className="text-sm text-soft">Loading dashboard metrics...</p>
      ) : data && (
        <>
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            {[
              { label: "Total Assessments", val: data.total_assessments, icon: Activity, col: "text-blue-600 dark:text-sky-400" },
              { label: "Female Assessments", val: data.female_assessments, icon: Sparkles, col: "text-sky-600 dark:text-sky-300" },
              { label: "Male Assessments", val: data.male_assessments, icon: UserCheck, col: "text-indigo-600 dark:text-indigo-400" },
              { label: "Couple Assessments", val: data.couple_assessments, icon: Users, col: "text-emerald-600 dark:text-emerald-400" },
            ].map(({ label, val, icon: Icon, col }) => (
              <div key={label} className="bg-surface rounded-2xl border border-line p-5 shadow-sm">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-semibold text-soft">{label}</span>
                  <Icon className={`w-4 h-4 ${col}`} />
                </div>
                <p className="text-3xl font-extrabold text-ink">{val}</p>
              </div>
            ))}
          </div>

          <div className="grid lg:grid-cols-2 gap-6">
            <div className="bg-surface rounded-2xl border border-line p-6 shadow-sm">
              <h3 className="text-sm font-bold text-ink mb-4">Score Distribution Across Assessments</h3>
              {data.total_assessments === 0 ? (
                <p className="text-sm text-soft py-12 text-center">
                  No assessments yet. Click "Load Synthetic Demo Samples" or start a new assessment.
                </p>
              ) : (
                <ResponsiveContainer width="100%" height={240}>
                  <BarChart data={data.risk_distribution}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#cbd5e1" opacity={0.4} />
                    <XAxis dataKey="bucket" tick={{ fontSize: 11, fill: "#64748b" }} />
                    <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: "#64748b" }} />
                    <Tooltip />
                    <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                      {data.risk_distribution.map((_, idx) => (
                        <Cell key={idx} fill={idx < 2 ? "#6366f1" : idx === 2 ? "#0ea5e9" : "#0B2545"} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              )}
            </div>

            <div className="bg-surface rounded-2xl border border-line p-6 shadow-sm">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-bold text-ink">Recent Assessments &amp; Prediction History</h3>
                <Link to="/history" className="text-xs font-semibold text-blue-600 dark:text-sky-400 hover:underline">
                  View all
                </Link>
              </div>
              {data.recent_assessments.length === 0 ? (
                <p className="text-sm text-soft py-12 text-center">No prediction history recorded yet.</p>
              ) : (
                <div className="divide-y divide-line">
                  {data.recent_assessments.map((a) => (
                    <div key={a.id} className="py-3 flex items-center justify-between gap-3 text-sm">
                      <div>
                        <p className="font-semibold text-ink">{a.patient_name}</p>
                        <p className="text-xs text-soft">
                          <span className="uppercase font-semibold">{a.assessment_type}</span> · {a.risk_category} ({(a.fused_score * 100).toFixed(1)}%)
                        </p>
                      </div>
                      <Link
                        to={`/results/${a.id}`}
                        className="inline-flex items-center gap-1 text-xs font-semibold text-blue-600 dark:text-sky-400 hover:underline shrink-0"
                      >
                        <Eye className="w-3.5 h-3.5" /> View
                      </Link>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </>
      )}
    </DashboardLayout>
  );
}
