import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Sparkles, AlertCircle } from "lucide-react";
import DashboardLayout from "../layouts/DashboardLayout.jsx";
import FormField from "../components/FormField.jsx";
import { runFemaleAssessment, getErrorMessage } from "../services/api.js";

const INITIAL = {
  full_name: "",
  age: "31",
  bmi: "23.8",
  duration_infertility_years: "1.5",
  cycle_regularity: "regular",
  amh_level: "2.7",
  fsh_level: "6.5",
  lh_level: "5.4",
  estradiol_level: "48",
  follicle_count: "13",
  pcos: "no",
  endometriosis: "no",
  diabetes: "no",
  previous_ivf: "no",
  smoking_status: "never",
};

export default function FemaleAssessment() {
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
      const res = await runFemaleAssessment({
        patient_info: { full_name: full_name || "Female Patient", age: Number(form.age || 30) },
        clinical_data,
      });
      navigate(`/results/${res.data.id}`);
    } catch (err) {
      setError(getErrorMessage(err, "Female assessment failed."));
    } finally {
      setLoading(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-subtle text-blue-600 dark:text-sky-400 flex items-center justify-center">
          <Sparkles className="w-5 h-5" />
        </div>
        <div>
          <h1 className="text-2xl font-extrabold text-ink">Female Fertility Assessment</h1>
          <p className="text-sm text-soft">
            Personal profile, endocrine biomarkers, ovarian reserve, and medical history. Blank numeric fields use cohort median imputation.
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
          <h2 className="text-base font-bold text-ink">Personal Information</h2>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
            <FormField label="Patient Name / Identifier" name="full_name" type="text" value={form.full_name} onChange={onChange} placeholder="e.g. Patient F-01" required />
            <FormField label="Age" name="age" unit="years" min={18} max={55} value={form.age} onChange={onChange} hint="Valid range: 18 - 55 yrs" />
            <FormField label="BMI" name="bmi" unit="kg/m2" min={14} max={60} value={form.bmi} onChange={onChange} hint="Typical reference: 18.5 - 24.9 kg/m2" />
            <FormField label="Infertility Duration" name="duration_infertility_years" unit="years" min={0} max={30} value={form.duration_infertility_years} onChange={onChange} />
            <FormField
              label="Menstrual Cycle Regularity"
              name="cycle_regularity"
              value={form.cycle_regularity}
              onChange={onChange}
              options={[
                { value: "regular", label: "Regular (26-32 days)" },
                { value: "irregular", label: "Irregular" },
                { value: "absent", label: "Absent (Amenorrhea)" },
              ]}
            />
          </div>
        </section>

        <section className="bg-surface rounded-2xl border border-line p-6 space-y-4">
          <h2 className="text-base font-bold text-ink">Clinical Biomarkers</h2>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
            <FormField label="AMH Level" name="amh_level" unit="ng/mL" min={0.01} max={25} value={form.amh_level} onChange={onChange} hint="Ovarian reserve marker (typical ~1.0 - 4.5 ng/mL)" />
            <FormField label="FSH Level (Day 3)" name="fsh_level" unit="IU/L" min={0.1} max={80} value={form.fsh_level} onChange={onChange} hint="Follicular baseline typically <= 10.0 IU/L" />
            <FormField label="LH Level (Day 3)" name="lh_level" unit="IU/L" min={0.1} max={80} value={form.lh_level} onChange={onChange} />
            <FormField label="Estradiol (E2)" name="estradiol_level" unit="pg/mL" min={1} max={1500} value={form.estradiol_level} onChange={onChange} />
            <FormField label="Antral Follicle Count (AFC)" name="follicle_count" unit="follicles" step="1" min={0} max={60} value={form.follicle_count} onChange={onChange} hint="Ultrasound AFC across both ovaries" />
          </div>
        </section>

        <section className="bg-surface rounded-2xl border border-line p-6 space-y-4">
          <h2 className="text-base font-bold text-ink">Medical History &amp; Lifestyle</h2>
          <div className="grid sm:grid-cols-2 lg:grid-cols-5 gap-4">
            <FormField label="PCOS" name="pcos" value={form.pcos} onChange={onChange} options={["no", "yes"]} />
            <FormField label="Endometriosis" name="endometriosis" value={form.endometriosis} onChange={onChange} options={["no", "yes"]} />
            <FormField label="Diabetes" name="diabetes" value={form.diabetes} onChange={onChange} options={["no", "yes"]} />
            <FormField label="Previous IVF" name="previous_ivf" value={form.previous_ivf} onChange={onChange} options={["no", "yes"]} />
            <FormField label="Smoking Status" name="smoking_status" value={form.smoking_status} onChange={onChange} options={["never", "former", "current"]} />
          </div>
        </section>

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={loading}
            className="rounded-xl bg-[#0B2545] hover:bg-blue-800 dark:bg-sky-500 dark:text-slate-950 text-white font-bold px-6 py-3 text-sm disabled:opacity-50"
          >
            {loading ? "Running Female AI Models..." : "Run Female Fertility Assessment"}
          </button>
        </div>
      </form>
    </DashboardLayout>
  );
}
