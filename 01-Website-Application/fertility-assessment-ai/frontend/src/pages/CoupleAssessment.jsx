import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Users, AlertCircle } from "lucide-react";
import DashboardLayout from "../layouts/DashboardLayout.jsx";
import FormField from "../components/FormField.jsx";
import ImageAnalysisCard from "../components/ImageAnalysisCard.jsx";
import { runCoupleAssessment, getErrorMessage } from "../services/api.js";

const INITIAL = {
  full_name: "",
  duration_infertility_years: "2.0",
  gender_factor: "combined",
  // Female
  age: "30",
  bmi: "24.2",
  cycle_regularity: "regular",
  amh_level: "2.5",
  fsh_level: "7.0",
  lh_level: "5.8",
  estradiol_level: "50",
  follicle_count: "12",
  pcos: "no",
  endometriosis: "no",
  diabetes: "no",
  previous_ivf: "no",
  smoking_status: "never",
  // Male
  male_age: "32",
  male_bmi: "25.2",
  sperm_count: "40",
  progressive_motility: "35",
  total_motility: "50",
  sperm_morphology: "5.0",
  semen_volume: "2.4",
  male_diabetes: "no",
  male_smoking_status: "never",
  previous_reproductive_issues: "no",
};

export default function CoupleAssessment() {
  const navigate = useNavigate();
  const [form, setForm] = useState(INITIAL);
  const [uploadedImage, setUploadedImage] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const onChange = (e) => setForm((p) => ({ ...p, [e.target.name]: e.target.value }));

  const onSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const { full_name, ...clinical_data } = form;
      const res = await runCoupleAssessment({
        patient_info: { full_name: full_name || "Couple Assessment", age: Number(form.age || 30) },
        image_path: uploadedImage?.image_path || null,
        image_type: uploadedImage?.image_type || null,
        clinical_data,
      });
      navigate(`/results/${res.data.id}`);
    } catch (err) {
      setError(getErrorMessage(err, "Couple assessment failed."));
    } finally {
      setLoading(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-subtle text-[#0B2545] dark:text-sky-300 flex items-center justify-center">
          <Users className="w-5 h-5" />
        </div>
        <div>
          <h1 className="text-2xl font-extrabold text-ink">Integrated Couple-Level Assessment</h1>
          <p className="text-sm text-soft">
            Evaluates individual female and male sub-profiles alongside the 16-feature IEEE couple model and optional reproductive imaging.
          </p>
        </div>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-rose-300 bg-rose-50 dark:bg-rose-950/40 p-3.5 text-sm text-rose-700 dark:text-rose-300">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <form onSubmit={onSubmit} className="space-y-6">
        <section className="bg-surface rounded-2xl border border-line p-6 space-y-4">
          <h2 className="text-base font-bold text-ink">Couple Identification &amp; Shared History</h2>
          <div className="grid sm:grid-cols-3 gap-4">
            <FormField label="Couple / Case Identifier" name="full_name" type="text" value={form.full_name} onChange={onChange} placeholder="e.g. Couple C-104" required />
            <FormField label="Infertility Duration" name="duration_infertility_years" unit="years" min={0} max={30} value={form.duration_infertility_years} onChange={onChange} />
            <FormField label="Suspected Primary Factor" name="gender_factor" value={form.gender_factor} onChange={onChange} options={["combined", "female", "male", "unexplained"]} />
          </div>
        </section>

        <div className="grid lg:grid-cols-2 gap-6">
          <section className="bg-surface rounded-2xl border border-line p-6 space-y-4">
            <h2 className="text-base font-bold text-blue-700 dark:text-sky-400">Female Partner Biomarkers &amp; History</h2>
            <div className="grid sm:grid-cols-2 gap-4">
              <FormField label="Female Age" name="age" unit="yrs" min={18} max={55} value={form.age} onChange={onChange} />
              <FormField label="Female BMI" name="bmi" unit="kg/m2" min={14} max={60} value={form.bmi} onChange={onChange} />
              <FormField label="Cycle Regularity" name="cycle_regularity" value={form.cycle_regularity} onChange={onChange} options={["regular", "irregular", "absent"]} />
              <FormField label="AMH Level" name="amh_level" unit="ng/mL" value={form.amh_level} onChange={onChange} />
              <FormField label="FSH Level" name="fsh_level" unit="IU/L" value={form.fsh_level} onChange={onChange} />
              <FormField label="LH Level" name="lh_level" unit="IU/L" value={form.lh_level} onChange={onChange} />
              <FormField label="Estradiol (E2)" name="estradiol_level" unit="pg/mL" value={form.estradiol_level} onChange={onChange} />
              <FormField label="Antral Follicle Count" name="follicle_count" unit="AFC" step="1" value={form.follicle_count} onChange={onChange} />
              <FormField label="PCOS" name="pcos" value={form.pcos} onChange={onChange} options={["no", "yes"]} />
              <FormField label="Endometriosis" name="endometriosis" value={form.endometriosis} onChange={onChange} options={["no", "yes"]} />
              <FormField label="Female Diabetes" name="diabetes" value={form.diabetes} onChange={onChange} options={["no", "yes"]} />
              <FormField label="Previous IVF" name="previous_ivf" value={form.previous_ivf} onChange={onChange} options={["no", "yes"]} />
              <FormField label="Female Smoking" name="smoking_status" value={form.smoking_status} onChange={onChange} options={["never", "former", "current"]} />
            </div>
          </section>

          <section className="bg-surface rounded-2xl border border-line p-6 space-y-4">
            <h2 className="text-base font-bold text-indigo-700 dark:text-indigo-400">Male Partner Semen &amp; History (WHO 6th Ed.)</h2>
            <div className="grid sm:grid-cols-2 gap-4">
              <FormField label="Male Age" name="male_age" unit="yrs" min={18} max={75} value={form.male_age} onChange={onChange} />
              <FormField label="Male BMI" name="male_bmi" unit="kg/m2" min={14} max={60} value={form.male_bmi} onChange={onChange} />
              <FormField label="Sperm Concentration" name="sperm_count" unit="M/mL" value={form.sperm_count} onChange={onChange} hint="WHO ref >= 16 M/mL" />
              <FormField label="Progressive Motility" name="progressive_motility" unit="%" value={form.progressive_motility} onChange={onChange} hint="WHO ref >= 30%" />
              <FormField label="Total Motility" name="total_motility" unit="%" value={form.total_motility} onChange={onChange} hint="WHO ref >= 42%" />
              <FormField label="Strict Morphology" name="sperm_morphology" unit="%" value={form.sperm_morphology} onChange={onChange} hint="WHO ref >= 4%" />
              <FormField label="Semen Volume" name="semen_volume" unit="mL" value={form.semen_volume} onChange={onChange} hint="WHO ref >= 1.4 mL" />
              <FormField label="Male Diabetes" name="male_diabetes" value={form.male_diabetes} onChange={onChange} options={["no", "yes"]} />
              <FormField label="Male Smoking" name="male_smoking_status" value={form.male_smoking_status} onChange={onChange} options={["never", "former", "current"]} />
              <FormField label="Prior Reproductive Issues" name="previous_reproductive_issues" value={form.previous_reproductive_issues} onChange={onChange} options={["no", "yes"]} />
            </div>
          </section>
        </div>

        <ImageAnalysisCard onUploaded={setUploadedImage} />

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={loading}
            className="rounded-xl bg-[#0B2545] hover:bg-blue-800 dark:bg-sky-500 dark:text-slate-950 text-white font-bold px-6 py-3 text-sm disabled:opacity-50"
          >
            {loading ? "Running Multimodal Assessment..." : "Run Integrated Couple Assessment"}
          </button>
        </div>
      </form>
    </DashboardLayout>
  );
}
