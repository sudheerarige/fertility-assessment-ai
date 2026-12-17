import { AlertTriangle } from "lucide-react";

export default function MedicalDisclaimer({ compact = false }) {
  return (
    <div
      className={`rounded-xl border border-amber-300/60 bg-amber-50/90 dark:bg-amber-950/30 dark:border-amber-700/50 ${
        compact ? "p-3 text-xs" : "p-4 text-sm"
      } text-amber-950 dark:text-amber-200 flex items-start gap-3`}
    >
      <AlertTriangle className="w-5 h-5 text-amber-600 dark:text-amber-400 shrink-0 mt-0.5" />
      <div>
        <p className="font-semibold">
          Research &amp; Clinical Decision-Support Prototype — Not a Medical Diagnosis
        </p>
        <p className="mt-0.5 opacity-90">
          Predictive models in this application are trained on synthetic clinical cohorts for
          research and educational demonstration. Outputs do not constitute a medically validated
          infertility diagnosis or pregnancy certainty. Always consult a qualified reproductive
          endocrinologist or urologist.
        </p>
      </div>
    </div>
  );
}
