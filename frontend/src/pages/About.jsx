import { useEffect, useState } from "react";
import { ExternalLink, Globe, Code2 } from "lucide-react";
import PublicLayout from "../layouts/PublicLayout.jsx";
import { getSystemStatus } from "../services/api.js";
import MedicalDisclaimer from "../components/MedicalDisclaimer.jsx";

const LIVE_URL = "https://fertility-assessment-ai.vercel.app";
const REPO_URL = "https://github.com/sudheerarige/fertility-assessment-ai";

export default function About() {
  const [status, setStatus] = useState(null);

  useEffect(() => {
    getSystemStatus().then((r) => setStatus(r.data)).catch(() => {});
  }, []);

  return (
    <PublicLayout>
      <div className="max-w-5xl mx-auto px-4 sm:px-6 py-12 space-y-10">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-blue-600 dark:text-sky-400">
            Research Foundation
          </span>
          <h1 className="text-3xl font-extrabold text-ink mt-1">
            Explainable Multimodal Machine Learning Framework for Fertility Outcome Prediction
          </h1>
          <p className="text-soft mt-3 leading-relaxed">
            Built upon our IEEE conference paper combining structured clinical biomarkers and
            reproductive imaging, <strong>Fertility Assessment AI</strong> unifies female endocrine
            evaluation, male semen analysis (WHO 6th Edition context), and couple-level interaction
            modeling inside an interpretable decision-support platform.
          </p>

          <div className="mt-5 grid sm:grid-cols-2 gap-4">
            <a
              href={LIVE_URL}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center justify-between gap-3 rounded-xl border border-blue-200 dark:border-sky-800/60 bg-blue-50/70 dark:bg-sky-950/30 px-4 py-3 text-sm transition hover:border-blue-400 dark:hover:border-sky-500"
            >
              <div className="flex items-center gap-3 min-w-0">
                <Globe className="w-5 h-5 text-blue-600 dark:text-sky-400 shrink-0" />
                <div className="min-w-0">
                  <p className="text-xs font-semibold uppercase tracking-wide text-blue-700 dark:text-sky-300">
                    Live Web Application
                  </p>
                  <p className="text-ink font-medium truncate">{LIVE_URL}</p>
                </div>
              </div>
              <ExternalLink className="w-4 h-4 text-soft shrink-0" />
            </a>

            <a
              href={REPO_URL}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center justify-between gap-3 rounded-xl border border-line bg-surface px-4 py-3 text-sm transition hover:border-blue-300 dark:hover:border-sky-600"
            >
              <div className="flex items-center gap-3 min-w-0">
                <Code2 className="w-5 h-5 text-soft shrink-0" />
                <div className="min-w-0">
                  <p className="text-xs font-semibold uppercase tracking-wide text-soft">
                    GitHub Repository
                  </p>
                  <p className="text-ink font-medium truncate">{REPO_URL}</p>
                </div>
              </div>
              <ExternalLink className="w-4 h-4 text-soft shrink-0" />
            </a>
          </div>
        </div>

        <MedicalDisclaimer />

        <div className="grid md:grid-cols-2 gap-6">
          <div className="bg-surface rounded-2xl border border-line p-6 space-y-3">
            <h2 className="text-lg font-bold text-ink">Research Objectives &amp; Methodology</h2>
            <ul className="text-sm text-soft space-y-2 list-disc pl-5">
              <li>Eliminate single-partner silos by integrating female ovarian reserve, male semen quality, and shared medical history.</li>
              <li>Standardize preprocessing via physiological range checks, cohort median imputation, categorical encoding, and StandardScaler across the 16-feature vector.</li>
              <li>Combine Random Forest and XGBoost (or GradientBoosting fallback) with optional CNN imaging via weighted late fusion when trained CNN weights are present.</li>
              <li>Provide triple-layer explainability using SHAP, LIME, and Grad-CAM alongside automated A4 PDF reporting.</li>
            </ul>
          </div>

          <div className="bg-surface rounded-2xl border border-line p-6 space-y-3">
            <h2 className="text-lg font-bold text-ink">Architecture &amp; Technology Stack</h2>
            <ul className="text-sm text-soft space-y-2 list-disc pl-5">
              <li><strong>Frontend:</strong> React 19, Vite, Tailwind CSS, Framer Motion, Recharts, Lucide Icons.</li>
              <li><strong>Backend:</strong> Python, FastAPI REST APIs, SQLAlchemy ORM (SQLite local / MySQL production).</li>
              <li><strong>AI/ML &amp; XAI:</strong> Scikit-learn Random Forest, XGBoost, TensorFlow/Keras CNN, SHAP, LIME, Grad-CAM.</li>
              <li><strong>PDF &amp; Security:</strong> ReportLab A4 reports, PBKDF2-SHA256 hashing, JWT auth, RBAC, and consent controls.</li>
            </ul>
          </div>
        </div>

        {status?.scopes && (
          <div className="bg-surface rounded-2xl border border-line p-6">
            <h2 className="text-lg font-bold text-ink mb-1">Live Prototype Model Manifest (Synthetic Cohort Benchmarks)</h2>
            <p className="text-xs text-soft mb-4">{status.prototype_notice}</p>
            <div className="grid sm:grid-cols-3 gap-4">
              {Object.entries(status.scopes).map(([scope, info]) => (
                <div key={scope} className="rounded-xl border border-line bg-canvas p-4 text-xs space-y-1.5">
                  <p className="font-bold uppercase text-blue-600 dark:text-sky-400">{scope} model ({info.n_features} features)</p>
                  <p className="text-soft">RF Test ROC-AUC: <strong className="text-ink">{info.random_forest?.roc_auc}</strong></p>
                  <p className="text-soft">RF Test Accuracy: <strong className="text-ink">{(info.random_forest?.accuracy * 100).toFixed(1)}%</strong></p>
                  <p className="text-soft">{info.secondary_model?.model_name}: <strong className="text-ink">{info.secondary_model?.roc_auc} AUC</strong></p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </PublicLayout>
  );
}
