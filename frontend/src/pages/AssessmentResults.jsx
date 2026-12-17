import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { FileDown, CheckCircle2, AlertCircle, ArrowLeft } from "lucide-react";
import DashboardLayout from "../layouts/DashboardLayout.jsx";
import RiskGauge from "../components/RiskGauge.jsx";
import ShapChart from "../components/ShapChart.jsx";
import LimePanel from "../components/LimePanel.jsx";
import { getAssessment, downloadReportPdf, getErrorMessage } from "../services/api.js";

export default function AssessmentResults() {
  const { id } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [downloading, setDownloading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    getAssessment(id)
      .then((res) => setData(res.data))
      .catch((err) => setError(getErrorMessage(err, "Could not load assessment results.")))
      .finally(() => setLoading(false));
  }, [id]);

  const handleDownload = async () => {
    setDownloading(true);
    try {
      await downloadReportPdf(id);
    } catch (err) {
      setError(getErrorMessage(err, "PDF download failed."));
    } finally {
      setDownloading(false);
    }
  };

  if (loading) {
    return (
      <DashboardLayout>
        <p className="text-sm text-soft">Loading assessment #{id}...</p>
      </DashboardLayout>
    );
  }

  if (error || !data) {
    return (
      <DashboardLayout>
        <div className="rounded-xl border border-rose-300 bg-rose-50 dark:bg-rose-950/30 p-4 text-sm text-rose-700 dark:text-rose-300">
          {error || "Assessment not found."}
        </div>
      </DashboardLayout>
    );
  }

  const nextSteps =
    data.couple_result?.next_steps ||
    data.female_result?.next_steps ||
    data.male_result?.next_steps ||
    [];

  return (
    <DashboardLayout>
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <Link to="/dashboard" className="inline-flex items-center gap-1 text-xs font-semibold text-blue-600 dark:text-sky-400 hover:underline mb-1">
            <ArrowLeft className="w-3.5 h-3.5" /> Back to Dashboard
          </Link>
          <h1 className="text-2xl font-extrabold text-ink">
            Assessment Results — {data.patient_name}
          </h1>
          <p className="text-xs text-soft">
            {data.patient_code} · <span className="uppercase font-semibold">{data.assessment_type}</span> · {data.created_at} · Prototype Synthetic Cohort Model
          </p>
        </div>

        <button
          onClick={handleDownload}
          disabled={downloading}
          className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold px-5 py-2.5 disabled:opacity-50"
        >
          <FileDown className="w-4 h-4" />
          {downloading ? "Generating A4 PDF..." : "Download A4 PDF Report"}
        </button>
      </div>

      {/* Top Grid: Risk Gauge + Model Probabilities + Sub-Scores */}
      <div className="grid lg:grid-cols-3 gap-6">
        <RiskGauge score={data.fused_score} riskCategory={data.risk_category} uncertainty={data.uncertainty} />

        <div className="bg-surface rounded-2xl border border-line p-6 shadow-sm space-y-3">
          <h3 className="text-sm font-bold text-ink">AI Model Probability Breakdown</h3>
          <div className="space-y-2.5 text-sm">
            <div className="flex justify-between">
              <span className="text-soft">Random Forest</span>
              <span className="font-bold text-ink">{((data.rf_score || 0) * 100).toFixed(1)}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-soft">{data.secondary_model_name || "Secondary Model"}</span>
              <span className="font-bold text-ink">{((data.secondary_score || 0) * 100).toFixed(1)}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-soft">CNN Imaging Branch</span>
              <span className="font-bold text-indigo-600 dark:text-indigo-400">
                {data.cnn_score != null ? `${(data.cnn_score * 100).toFixed(1)}%` : "Unavailable"}
              </span>
            </div>
            <div className="pt-2 border-t border-line text-xs text-soft">
              Fusion Mode: <strong className="text-ink">{data.uncertainty?.fusion_mode}</strong>
            </div>
          </div>
        </div>

        <div className="bg-surface rounded-2xl border border-line p-6 shadow-sm space-y-3">
          <h3 className="text-sm font-bold text-ink">Partner Sub-Assessments</h3>
          <div className="space-y-2.5 text-sm">
            {data.female_result && (
              <div className="flex justify-between">
                <span className="text-soft">Female Clinical Sub-Score</span>
                <span className="font-bold text-blue-600 dark:text-sky-400">
                  {(data.female_result.clinical_score * 100).toFixed(1)}%
                </span>
              </div>
            )}
            {data.male_result && (
              <div className="flex justify-between">
                <span className="text-soft">Male Clinical Sub-Score</span>
                <span className="font-bold text-indigo-600 dark:text-indigo-400">
                  {(data.male_result.clinical_score * 100).toFixed(1)}%
                </span>
              </div>
            )}
            {data.couple_result && (
              <div className="pt-2 border-t border-line space-y-1">
                {data.couple_result.interactions?.map((txt, i) => (
                  <p key={i} className="text-xs text-soft leading-relaxed">{txt}</p>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Biomarker Reference Findings */}
      <div className="grid md:grid-cols-2 gap-6">
        {data.female_result && (
          <div className="bg-surface rounded-2xl border border-line p-6 shadow-sm space-y-3">
            <h3 className="text-base font-bold text-blue-700 dark:text-sky-400">Female Biomarker Evaluation</h3>
            <div className="space-y-2">
              {data.female_result.biomarker_findings?.map((b, i) => (
                <div key={i} className="rounded-xl border border-line bg-canvas p-3 text-xs">
                  <div className="flex justify-between font-bold text-ink">
                    <span>{b.marker}</span>
                    <span>{b.value} · {b.status}</span>
                  </div>
                  <p className="text-soft mt-1">{b.note}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {data.male_result && (
          <div className="bg-surface rounded-2xl border border-line p-6 shadow-sm space-y-3">
            <h3 className="text-base font-bold text-indigo-700 dark:text-indigo-400">Male Semen Evaluation (WHO 6th Ed.)</h3>
            <div className="space-y-2">
              {data.male_result.biomarker_findings?.map((b, i) => (
                <div key={i} className="rounded-xl border border-line bg-canvas p-3 text-xs">
                  <div className="flex justify-between font-bold text-ink">
                    <span>{b.marker}</span>
                    <span>{b.value} · {b.status}</span>
                  </div>
                  <p className="text-soft mt-1">{b.note}</p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* XAI: SHAP & LIME */}
      <div className="grid lg:grid-cols-2 gap-6">
        <ShapChart shapData={data.shap_values} />
        <LimePanel limeData={data.lime_explanation} />
      </div>

      {/* Medical Image Analysis & Grad-CAM Status */}
      {data.image_analysis && (
        <div className="bg-surface rounded-2xl border border-line p-6 shadow-sm space-y-2">
          <h3 className="text-base font-bold text-ink">Reproductive Image Analysis &amp; Grad-CAM</h3>
          <p className="text-sm text-soft">{data.image_analysis.summary}</p>
          <p className="text-xs text-soft">
            Grad-CAM Status: <strong className="text-ink">{data.image_analysis.gradcam_message}</strong>
          </p>
        </div>
      )}

      {/* Next Steps */}
      {nextSteps.length > 0 && (
        <div className="bg-surface rounded-2xl border border-line p-6 shadow-sm space-y-3">
          <h3 className="text-base font-bold text-ink">Suggested Next Steps for Specialist Discussion</h3>
          <ul className="space-y-2 text-sm text-soft">
            {nextSteps.map((st, idx) => (
              <li key={idx} className="flex items-start gap-2">
                <CheckCircle2 className="w-4 h-4 text-blue-600 dark:text-sky-400 shrink-0 mt-0.5" />
                <span>{st}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </DashboardLayout>
  );
}
