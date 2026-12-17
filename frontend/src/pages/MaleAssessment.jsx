import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { UserCheck, AlertCircle, Info } from "lucide-react";
import DashboardLayout from "../layouts/DashboardLayout.jsx";
import FormField from "../components/FormField.jsx";
import { runMaleAssessment, getErrorMessage } from "../services/api.js";

const INITIAL = {
  full_name: "",
  male_age: "33",
  male_bmi: "25.4",
  duration_infertility_years: "1.5",
  sperm_count: "42",
  progressive_motility: "36",
  total_motility: "52",
  sperm_morphology: "5.5",
  semen_volume: "2.5",
  male_diabetes: "no",
  male_smoking_status: "never",
  previous_reproductive_issues: "no",
};

export default function MaleAssessment() {
  const navigate = useNavigate();
  const [form, setForm] = useState(INITIAL);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const onChange = (e) => setForm((p) => ({ ...p, [e.target.name]: e.target.value }));

  const onSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const { full_name, ...clinical_data } = form;
      const res = await runMaleAssessment({
        patient_info: { full_name: full_name || "Male Patient", age: Number(form.male_age || 33) },
        clinical_data,
      });
      navigate(`/results/${res.data.id}`);
    } catch (err) {
      setError(getErrorMessage(err, "Male assessment failed."));
    } finally {
      setLoading(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-subtle text-indigo-600 dark:text-indigo-400 flex items-center justify-center">
          <UserCheck className="w-5 h-5" />
        </div>
        <div>
          <h1 className="text-2xl font-extrabold text-ink">Male Fertility Assessment</h1>
          <p className="text-sm text-soft">
            Andrology profile, WHO 6th Edition semen parameters, and reproductive history.
          </p>
        </div>
      </div>

      <div className="rounded-xl border border-blue-200 dark:border-sky-800 bg-subtle/60 p-3.5 text-xs text-ink flex items-start gap-2.5">
        <Info className="w-4 h-4 text-blue-600 dark:text-sky-400 shrink-0 mt-0.5" />
        <span>
          <strong>WHO 6th Edition Context:</strong> Reference limits (volume ≥ 1.4 mL, concentration ≥ 16 M/mL,
          progressive motility ≥ 30%, total motility ≥ 42%, morphology ≥ 4%) represent continuous 5th-percentile
          distributions, not absolute binary diagnoses of fertility or infertility.
        </span>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-rose-300 bg-rose-50 dark:bg-rose-950/40 p-3.5 text-sm text-rose-700 dark:text-rose-300">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <form onSubmit={onSubmit} className="space-y-6">
        <section className="bg-surface rounded-2xl border border-line p-6 space-y-4">
          <h2 className="text-base font-bold text-ink">Personal Information</h2>
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <FormField label="Patient Name / Identifier" name="full_name" type="text" value={form.full_name} onChange={onChange} placeholder="e.g. Patient M-01" required />
            <FormField label="Age" name="male_age" unit="years" min={18} max={75} value={form.male_age} onChange={onChange} />
            <FormField label="BMI" name="male_bmi" unit="kg/m2" min={14} max={60} value={form.male_bmi} onChange={onChange} />
            <FormField label="Infertility Duration" name="duration_infertility_years" unit="years" min={0} max={30} value={form.duration_infertility_years} onChange={onChange} />
          </div>
        </section>

        <section className="bg-surface rounded-2xl border border-line p-6 space-y-4">
          <h2 className="text-base font-bold text-ink">Semen Analysis Parameters</h2>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
            <FormField label="Sperm Concentration" name="sperm_count" unit="M/mL" min={0} max={400} value={form.sperm_count} onChange={onChange} hint="WHO 6th Ed. reference: >= 16 M/mL" />
            <FormField label="Progressive Motility" name="progressive_motility" unit="%" min={0} max={100} value={form.progressive_motility} onChange={onChange} hint="WHO 6th Ed. reference: >= 30%" />
            <FormField label="Total Motility" name="total_motility" unit="%" min={0} max={100} value={form.total_motility} onChange={onChange} hint="WHO 6th Ed. reference: >= 42%" />
            <FormField label="Sperm Morphology (Strict)" name="sperm_morphology" unit="% normal" min={0} max={100} value={form.sperm_morphology} onChange={onChange} hint="WHO 6th Ed. reference: >= 4%" />
            <FormField label="Semen Volume" name="semen_volume" unit="mL" min={0} max={15} value={form.semen_volume} onChange={onChange} hint="WHO 6th Ed. reference: >= 1.4 mL" />
          </div>
        </section>

        <section className="bg-surface rounded-2xl border border-line p-6 space-y-4">
          <h2 className="text-base font-bold text-ink">Medical History &amp; Lifestyle</h2>
          <div className="grid sm:grid-cols-3 gap-4">
            <FormField label="Diabetes" name="male_diabetes" value={form.male_diabetes} onChange={onChange} options={["no", "yes"]} />
            <FormField label="Smoking Status" name="male_smoking_status" value={form.male_smoking_status} onChange={onChange} options={["never", "former", "current"]} />
            <FormField label="Prior Reproductive Health Issues" name="previous_reproductive_issues" value={form.previous_reproductive_issues} onChange={onChange} options={["no", "yes"]} hint="e.g. varicocele, infection, cryptorchidism" />
          </div>
        </section>

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={loading}
            className="rounded-xl bg-[#0B2545] hover:bg-blue-800 dark:bg-sky-500 dark:text-slate-950 text-white font-bold px-6 py-3 text-sm disabled:opacity-50"
          >
            {loading ? "Running Male AI Models..." : "Run Male Fertility Assessment"}
          </button>
        </div>
      </form>
    </DashboardLayout>
  );
}
