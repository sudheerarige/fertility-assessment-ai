import { ShieldAlert, ShieldCheck, Info } from "lucide-react";

export default function RiskGauge({ score, riskCategory, uncertainty }) {
  const pct = Math.round((score || 0) * 100);
  const isLowRisk = (riskCategory || "").includes("Low");
  const isModRisk = (riskCategory || "").includes("Moderate");

  const accent = isLowRisk
    ? "text-emerald-600 dark:text-emerald-400"
    : isModRisk
    ? "text-amber-600 dark:text-amber-400"
    : "text-rose-600 dark:text-rose-400";

  const barBg = isLowRisk
    ? "bg-emerald-500"
    : isModRisk
    ? "bg-amber-500"
    : "bg-rose-500";

  const badgeClass = isLowRisk
    ? "bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950/40 dark:text-emerald-300 dark:border-emerald-800"
    : isModRisk
    ? "bg-amber-50 text-amber-700 border-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:border-amber-800"
    : "bg-rose-50 text-rose-700 border-rose-200 dark:bg-rose-950/40 dark:text-rose-300 dark:border-rose-800";

  return (
    <div className="bg-surface rounded-2xl border border-line p-6 shadow-sm">
      <div className="flex items-start justify-between gap-2 mb-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-soft">
            Integrated Assessment Index
          </p>
          <h3 className={`text-lg font-bold mt-1 ${accent}`}>{riskCategory}</h3>
        </div>
        <span className={`inline-flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1 rounded-full border ${badgeClass}`}>
          {isLowRisk ? <ShieldCheck className="w-3.5 h-3.5" /> : <ShieldAlert className="w-3.5 h-3.5" />}
          {pct}%
        </span>
      </div>

      <div className="w-full h-3 rounded-full bg-subtle overflow-hidden mb-3">
        <div className={`h-full rounded-full transition-all duration-500 ${barBg}`} style={{ width: `${pct}%` }} />
      </div>

      {uncertainty && (
        <div className="mt-4 pt-3 border-t border-line text-xs text-soft space-y-1.5">
          <div className="flex justify-between">
            <span>RF 95% Tree Dispersion CI:</span>
            <span className="font-semibold text-ink">
              {((uncertainty.rf_tree_ci95_low || 0) * 100).toFixed(1)}% – {((uncertainty.rf_tree_ci95_high || 0) * 100).toFixed(1)}%
            </span>
          </div>
          <div className="flex justify-between">
            <span>Ensemble Disagreement:</span>
            <span className="font-semibold text-ink">
              {((uncertainty.ensemble_disagreement || 0) * 100).toFixed(1)} pp
            </span>
          </div>
          <div className="flex items-start gap-1.5 pt-1 text-[11px] opacity-90">
            <Info className="w-3.5 h-3.5 shrink-0 mt-0.5 text-blue-500" />
            <span>{uncertainty.clinical_framing}</span>
          </div>
        </div>
      )}
    </div>
  );
}
