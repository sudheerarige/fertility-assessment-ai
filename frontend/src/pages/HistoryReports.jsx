import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Search, FileDown, Eye, Trash2 } from "lucide-react";
import DashboardLayout from "../layouts/DashboardLayout.jsx";
import { listAssessments, downloadReportPdf, deleteAssessment, getErrorMessage } from "../services/api.js";

export default function HistoryReports() {
  const [items, setItems] = useState([]);
  const [search, setSearch] = useState("");
  const [typeFilter, setTypeFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = () => {
    setLoading(true);
    listAssessments({
      ...(typeFilter ? { assessment_type: typeFilter } : {}),
      ...(search ? { search } : {}),
    })
      .then((r) => setItems(r.data))
      .catch((e) => setError(getErrorMessage(e, "Could not load assessment history.")))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, [typeFilter]);

  const handleDelete = async (id) => {
    try {
      await deleteAssessment(id);
      setItems((prev) => prev.filter((x) => x.id !== id));
    } catch (e) {
      setError(getErrorMessage(e, "Failed to delete assessment."));
    }
  };

  return (
    <DashboardLayout>
      <div>
        <h1 className="text-2xl font-extrabold text-ink">Assessment History &amp; PDF Reports</h1>
        <p className="text-sm text-soft">
          Search, filter by assessment pathway, download A4 clinical PDF summaries, or remove records under data-retention rules.
        </p>
      </div>

      <div className="flex flex-wrap gap-3 items-center">
        <div className="relative flex-1 min-w-[220px]">
          <Search className="w-4 h-4 text-soft absolute left-3 top-2.5" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && load()}
            placeholder="Search by patient name, code, or risk category..."
            className="w-full rounded-xl border border-line bg-surface pl-9 pr-3 py-2 text-sm text-ink"
          />
        </div>
        <select
          value={typeFilter}
          onChange={(e) => setTypeFilter(e.target.value)}
          className="rounded-xl border border-line bg-surface px-3 py-2 text-sm text-ink"
        >
          <option value="">All Pathways</option>
          <option value="female">Female Only</option>
          <option value="male">Male Only</option>
          <option value="couple">Couple-Level</option>
        </select>
        <button
          onClick={load}
          className="rounded-xl bg-[#0B2545] text-white dark:bg-sky-500 dark:text-slate-950 px-4 py-2 text-sm font-semibold"
        >
          Search
        </button>
      </div>

      {error && (
        <div className="rounded-xl border border-rose-300 bg-rose-50 dark:bg-rose-950/30 p-3 text-xs text-rose-700 dark:text-rose-300">
          {error}
        </div>
      )}

      {loading ? (
        <p className="text-sm text-soft">Loading records...</p>
      ) : items.length === 0 ? (
        <div className="bg-surface rounded-2xl border border-line p-10 text-center text-sm text-soft">
          No assessments match the current filter.
        </div>
      ) : (
        <div className="bg-surface rounded-2xl border border-line divide-y divide-line overflow-hidden">
          {items.map((a) => (
            <div key={a.id} className="p-4 sm:px-6 flex flex-wrap items-center justify-between gap-4">
              <div>
                <p className="font-bold text-ink">
                  {a.patient_name}{" "}
                  <span className="text-xs font-normal text-soft">({a.patient_code})</span>
                </p>
                <p className="text-xs text-soft mt-0.5">
                  <span className="uppercase font-semibold text-blue-600 dark:text-sky-400">{a.assessment_type}</span>
                  {" · "}
                  {a.risk_category} ({(a.fused_score * 100).toFixed(1)}%)
                  {" · "}
                  {a.created_at}
                </p>
              </div>

              <div className="flex items-center gap-3 text-xs font-semibold">
                <Link
                  to={`/results/${a.id}`}
                  className="inline-flex items-center gap-1 text-blue-600 dark:text-sky-400 hover:underline"
                >
                  <Eye className="w-3.5 h-3.5" /> View
                </Link>
                <button
                  onClick={() => downloadReportPdf(a.id)}
                  className="inline-flex items-center gap-1 text-indigo-600 dark:text-indigo-400 hover:underline"
                >
                  <FileDown className="w-3.5 h-3.5" /> A4 PDF
                </button>
                <button
                  onClick={() => handleDelete(a.id)}
                  className="inline-flex items-center gap-1 text-rose-600 dark:text-rose-400 hover:underline"
                >
                  <Trash2 className="w-3.5 h-3.5" /> Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </DashboardLayout>
  );
}
