import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell, ReferenceLine,
} from "recharts";

export default function ShapChart({ shapData }) {
  const contributions = shapData?.contributions || shapData || {};
  const data = Object.entries(contributions)
    .slice(0, 10)
    .map(([feature, value]) => ({
      feature: feature.replace(/_/g, " "),
      value: Number(Number(value).toFixed(4)),
    }))
    .sort((a, b) => Math.abs(b.value) - Math.abs(a.value));

  if (data.length === 0) return null;

  return (
    <div className="bg-surface rounded-2xl border border-line p-6 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
        <div>
          <h3 className="text-base font-bold text-ink">SHAP — Feature Contribution Breakdown</h3>
          <p className="text-xs text-soft">
            Method: {shapData?.method || "TreeExplainer"} (positive pushes toward favorable score; negative pushes toward elevated risk)
          </p>
        </div>
      </div>

      <ResponsiveContainer width="100%" height={Math.max(260, data.length * 32)}>
        <BarChart data={data} layout="vertical" margin={{ left: 20, right: 24 }}>
          <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#cbd5e1" opacity={0.4} />
          <XAxis type="number" tick={{ fontSize: 11, fill: "#64748b" }} />
          <YAxis
            dataKey="feature"
            type="category"
            width={165}
            tick={{ fontSize: 11, fill: "#475569" }}
          />
          <ReferenceLine x={0} stroke="#334155" />
          <Tooltip formatter={(v) => [Number(v).toFixed(4), "SHAP Contribution"]} />
          <Bar dataKey="value" radius={[0, 4, 4, 0]}>
            {data.map((entry, idx) => (
              <Cell key={idx} fill={entry.value >= 0 ? "#0ea5e9" : "#6366f1"} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>

      <div className="flex items-center gap-6 mt-3 text-xs text-soft">
        <span className="inline-flex items-center gap-1.5">
          <span className="w-3 h-3 rounded bg-sky-500 inline-block" /> Favorable driver (+)
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="w-3 h-3 rounded bg-indigo-500 inline-block" /> Risk-elevating driver (-)
        </span>
      </div>
    </div>
  );
}
