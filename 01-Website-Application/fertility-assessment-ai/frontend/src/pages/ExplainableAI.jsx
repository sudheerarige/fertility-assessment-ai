import { useEffect, useState } from "react";
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
} from "recharts";
import DashboardLayout from "../layouts/DashboardLayout.jsx";
import ShapChart from "../components/ShapChart.jsx";
import LimePanel from "../components/LimePanel.jsx";
import { listAssessments, getSystemStatus } from "../services/api.js";

export default function ExplainableAI() {
  const [assessments, setAssessments] = useState([]);
  const [selected, setSelected] = useState(null);
  const [status, setStatus] = useState(null);

  useEffect(() => {
    Promise.all([listAssessments(), getSystemStatus()])
      .then(([aRes, sRes]) => {
        setAssessments(aRes.data);
        if (aRes.data.length > 0) setSelected(aRes.data[0]);
        setStatus(sRes.data);
      })
      .catch(() => {});
  }, []);

  const globalImp = selected?.couple_result?.global_importance
    || selected?.female_result?.global_importance
    || selected?.male_result?.global_importance
    || {};

  const globalData = Object.entries(globalImp)
    .slice(0, 10)
    .map(([k, v]) => ({ feature: k.replace(/_/g, " "), importance: Number((v * 100).toFixed(2)) }));

  return (
    <DashboardLayout>
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-ink">Explainable AI (XAI) Explorer</h1>
          <p className="text-sm text-soft">
            Inspect global feature importance, individual SHAP attributions, LIME local rules, and Grad-CAM status.
          </p>
        </div>

        {assessments.length > 0 && (
          <select
            value={selected?.id || ""}
            onChange={(e) => {
              const found = assessments.find((a) => String(a.id) === e.target.value);
              setSelected(found || null);
            }}
            className="rounded-xl border border-line bg-surface px-3.5 py-2 text-sm text-ink"
          >
            {assessments.map((a) => (
              <option key={a.id} value={a.id}>
                #{a.id} — {a.patient_name} ({a.assessment_type.toUpperCase()})
              </option>
            ))}
          </select>
        )}
      </div>

      {!selected ? (
        <div className="bg-surface rounded-2xl border border-line p-10 text-center text-sm text-soft">
          Run an assessment or load synthetic demo samples from the Dashboard to inspect XAI explanations.
        </div>
      ) : (
        <div className="space-y-6">
          {globalData.length > 0 && (
            <div className="bg-surface rounded-2xl border border-line p-6 shadow-sm">
              <h3 className="text-base font-bold text-ink mb-1">Global Random Forest Feature Importance (%)</h3>
              <p className="text-xs text-soft mb-4">Gini impurity importance across the trained synthetic cohort model.</p>
              <ResponsiveContainer width="100%" height={270}>
                <BarChart data={globalData} layout="vertical" margin={{ left: 20, right: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#cbd5e1" opacity={0.4} />
                  <XAxis type="number" unit="%" tick={{ fontSize: 11, fill: "#64748b" }} />
                  <YAxis dataKey="feature" type="category" width={165} tick={{ fontSize: 11, fill: "#475569" }} />
                  <Tooltip formatter={(v) => [`${v}%`, "Importance"]} />
                  <Bar dataKey="importance" fill="#0B2545" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}

          <div className="grid lg:grid-cols-2 gap-6">
            <ShapChart shapData={selected.shap_values} />
            <LimePanel limeData={selected.lime_explanation} />
          </div>

          <div className="bg-surface rounded-2xl border border-line p-6 shadow-sm text-sm">
            <h3 className="text-base font-bold text-ink mb-1">Grad-CAM Convolutional Visual Explainability</h3>
            <p className="text-soft">
              {selected.image_analysis?.gradcam_message || status?.cnn_status?.message}
            </p>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
