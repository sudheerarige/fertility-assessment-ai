import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  Activity, ArrowRight, Brain, FileText, Microscope,
  ShieldCheck, Sparkles, UserCheck, Users, Layers,
} from "lucide-react";
import PublicLayout from "../layouts/PublicLayout.jsx";
import MedicalDisclaimer from "../components/MedicalDisclaimer.jsx";

const PIPELINE = [
  { step: "01", title: "Female, Male & Couple Intake", desc: "Validated clinical forms with units, missing-value imputation, and WHO/ASRM context." },
  { step: "02", title: "16-Feature Clinical Vector", desc: "Cleaning, categorical encoding, and StandardScaler normalization aligned to the IEEE paper." },
  { step: "03", title: "RF + XGBoost + CNN Fusion", desc: "Dual tree ensembles plus trained CNN imaging branch via weighted late fusion when available." },
  { step: "04", title: "SHAP, LIME & Grad-CAM", desc: "Transparent global importance, local patient rules, and visual heatmaps plus A4 PDF export." },
];

export default function Home() {
  return (
    <PublicLayout>
      {/* Hero */}
      <section className="relative overflow-hidden border-b border-line bg-gradient-to-br from-[#0B2545] via-[#103868] to-[#312e81] text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-20 lg:py-24 grid lg:grid-cols-12 gap-10 items-center">
          <motion.div
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.45 }}
            className="lg:col-span-7 space-y-6"
          >
            <span className="inline-flex items-center gap-2 rounded-full bg-white/10 border border-white/20 px-3.5 py-1 text-xs font-semibold text-sky-200">
              <Activity className="w-3.5 h-3.5" />
              IEEE Explainable Multimodal Research Prototype
            </span>
            <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight leading-tight">
              Fertility Assessment AI – Intelligent Fertility &amp; Infertility Prediction System
            </h1>
            <p className="text-base sm:text-lg text-sky-100/90 max-w-2xl">
              Integrated female, male, and couple-level reproductive risk assessment combining
              16 clinical biomarkers, optional reproductive medical imaging, tree ensembles, and
              SHAP / LIME / Grad-CAM explainability.
            </p>
            <div className="flex flex-wrap gap-3 pt-2">
              <Link
                to="/assess/couple"
                className="inline-flex items-center gap-2 rounded-xl bg-sky-400 hover:bg-sky-300 text-slate-950 font-bold px-6 py-3 text-sm transition-colors shadow-lg"
              >
                Start Assessment <ArrowRight className="w-4 h-4" />
              </Link>
              <Link
                to="/about"
                className="inline-flex items-center gap-2 rounded-xl bg-white/10 hover:bg-white/20 border border-white/20 text-white font-semibold px-6 py-3 text-sm transition-colors"
              >
                Explore Research Architecture
              </Link>
            </div>
          </motion.div>

          {/* Medical Illustration / Architecture Card */}
          <motion.div
            initial={{ opacity: 0, scale: 0.96 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.5, delay: 0.1 }}
            className="lg:col-span-5"
          >
            <div className="rounded-2xl bg-white/10 backdrop-blur-md border border-white/20 p-6 space-y-4 shadow-2xl">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold uppercase tracking-wider text-sky-200">
                  Multimodal Clinical Vector
                </span>
                <span className="text-xs px-2.5 py-0.5 rounded-full bg-indigo-500/40 border border-indigo-300/30">
                  XAI Enabled
                </span>
              </div>
              <div className="grid grid-cols-2 gap-3 text-sm">
                <div className="rounded-xl bg-white/10 p-3.5">
                  <Sparkles className="w-5 h-5 text-sky-300 mb-1.5" />
                  <p className="font-bold">Female Endocrine</p>
                  <p className="text-xs text-sky-100/80">AMH, FSH, LH, E2, AFC, PCOS, Cycle</p>
                </div>
                <div className="rounded-xl bg-white/10 p-3.5">
                  <UserCheck className="w-5 h-5 text-indigo-300 mb-1.5" />
                  <p className="font-bold">Male Semen (WHO 6th)</p>
                  <p className="text-xs text-sky-100/80">Conc., Prog/Total Motility, Morph., Vol.</p>
                </div>
                <div className="rounded-xl bg-white/10 p-3.5">
                  <Microscope className="w-5 h-5 text-emerald-300 mb-1.5" />
                  <p className="font-bold">Reproductive Imaging</p>
                  <p className="text-xs text-sky-100/80">Ultrasound, Embryo &amp; Semen CNN</p>
                </div>
                <div className="rounded-xl bg-white/10 p-3.5">
                  <Brain className="w-5 h-5 text-amber-300 mb-1.5" />
                  <p className="font-bold">SHAP + LIME + PDF</p>
                  <p className="text-xs text-sky-100/80">Transparent Drivers &amp; A4 Report</p>
                </div>
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Disclaimer Banner */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 pt-8">
        <MedicalDisclaimer />
      </section>

      {/* Male, Female, Couple Sections */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 py-16">
        <div className="max-w-2xl mb-10">
          <span className="text-xs font-bold uppercase tracking-wider text-blue-600 dark:text-sky-400">
            Comprehensive Evaluation Pathways
          </span>
          <h2 className="text-2xl sm:text-3xl font-bold text-ink mt-1">
            Dedicated Female, Male &amp; Integrated Couple Assessments
          </h2>
        </div>

        <div className="grid md:grid-cols-3 gap-6">
          <div className="bg-surface rounded-2xl border border-line p-6 shadow-sm flex flex-col justify-between">
            <div>
              <Sparkles className="w-7 h-7 text-blue-600 dark:text-sky-400 mb-3" />
              <h3 className="text-lg font-bold text-ink mb-2">Female Fertility Assessment</h3>
              <p className="text-sm text-soft">
                Evaluates AMH, FSH, LH, Estradiol, Antral Follicle Count (AFC), menstrual cycle
                regularity, PCOS, endometriosis, and prior IVF history.
              </p>
            </div>
            <Link to="/assess/female" className="mt-5 inline-flex items-center gap-1.5 text-sm font-semibold text-blue-600 dark:text-sky-400 hover:underline">
              Open Female Form <ArrowRight className="w-4 h-4" />
            </Link>
          </div>

          <div className="bg-surface rounded-2xl border border-line p-6 shadow-sm flex flex-col justify-between">
            <div>
              <UserCheck className="w-7 h-7 text-indigo-600 dark:text-indigo-400 mb-3" />
              <h3 className="text-lg font-bold text-ink mb-2">Male Fertility Assessment</h3>
              <p className="text-sm text-soft">
                Assesses sperm concentration, progressive &amp; total motility, morphology, and
                semen volume alongside WHO 6th Edition reference intervals.
              </p>
            </div>
            <Link to="/assess/male" className="mt-5 inline-flex items-center gap-1.5 text-sm font-semibold text-indigo-600 dark:text-indigo-400 hover:underline">
              Open Male Form <ArrowRight className="w-4 h-4" />
            </Link>
          </div>

          <div className="bg-surface rounded-2xl border border-blue-300 dark:border-sky-700 p-6 shadow-sm flex flex-col justify-between bg-subtle/40">
            <div>
              <Users className="w-7 h-7 text-[#0B2545] dark:text-sky-300 mb-3" />
              <h3 className="text-lg font-bold text-ink mb-2">Couple-Level Multimodal Assessment</h3>
              <p className="text-sm text-soft">
                Combines female ovarian reserve, male semen quality, shared history, and optional
                ultrasound/embryo/semen imaging using the 16-feature IEEE model.
              </p>
            </div>
            <Link to="/assess/couple" className="mt-5 inline-flex items-center gap-1.5 text-sm font-semibold text-[#0B2545] dark:text-sky-300 hover:underline">
              Start Couple Assessment <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </section>

      {/* How the System Works */}
      <section className="border-y border-line bg-surface py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6">
          <div className="max-w-2xl mb-10">
            <span className="text-xs font-bold uppercase tracking-wider text-indigo-600 dark:text-indigo-400">
              How It Works
            </span>
            <h2 className="text-2xl sm:text-3xl font-bold text-ink mt-1">
              From Clinical Biomarkers to Transparent Decision Support
            </h2>
          </div>

          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
            {PIPELINE.map((item) => (
              <div key={item.step} className="rounded-2xl border border-line bg-canvas p-5">
                <span className="text-2xl font-extrabold text-blue-600/30 dark:text-sky-400/30">{item.step}</span>
                <h3 className="font-bold text-ink mt-1 mb-2">{item.title}</h3>
                <p className="text-xs text-soft leading-relaxed">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Key Features */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 py-16">
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {[
            { icon: Layers, title: "Multimodal Late Fusion", desc: "Integrates Random Forest, XGBoost / Gradient Boosting, and CNN scores when trained imaging weights are available." },
            { icon: Brain, title: "SHAP, LIME & Grad-CAM", desc: "Global feature importance, local patient-specific factor rules, and convolutional image heatmaps." },
            { icon: FileText, title: "Clinic-Ready A4 PDF Reports", desc: "Download structured reports containing biomarker tables, SHAP charts, LIME rules, and medical disclaimers." },
            { icon: ShieldCheck, title: "Secure RBAC & Privacy", desc: "PBKDF2 password hashing, JWT tokens, researcher de-identification, consent tracking, and deletion controls." },
            { icon: Microscope, title: "Honest Uncertainty & Status", desc: "Displays 95% estimator intervals, prototype notices, and unavailable CNN status rather than fabricated outputs." },
            { icon: Activity, title: "SQLite / MySQL Persistence", desc: "Full SQLAlchemy ORM tracking patients, assessments, uploaded scans, and report archives." },
          ].map(({ icon: Icon, title, desc }) => (
            <div key={title} className="rounded-2xl border border-line bg-surface p-6">
              <Icon className="w-6 h-6 text-blue-600 dark:text-sky-400 mb-3" />
              <h3 className="font-bold text-ink mb-1.5">{title}</h3>
              <p className="text-sm text-soft">{desc}</p>
            </div>
          ))}
        </div>
      </section>
    </PublicLayout>
  );
}
