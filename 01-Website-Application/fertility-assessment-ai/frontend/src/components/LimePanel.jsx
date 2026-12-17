export default function LimePanel({ limeData }) {
  const items = limeData?.explanation || [];
  if (items.length === 0) return null;

  return (
    <div className="bg-surface rounded-2xl border border-line p-6 shadow-sm">
      <div className="mb-4">
        <h3 className="text-base font-bold text-ink">LIME — Local Patient-Specific Factors</h3>
        <p className="text-xs text-soft">
          Method: {limeData?.method || "LimeTabularExplainer"}
        </p>
      </div>
      <div className="space-y-2.5">
        {items.map(([rule, weight], idx) => {
          const pos = Number(weight) >= 0;
          return (
            <div
              key={idx}
              className="flex items-center justify-between gap-4 rounded-lg border border-line bg-subtle/40 px-3.5 py-2 text-sm"
            >
              <span className="text-ink font-medium">{rule}</span>
              <span
                className={`font-bold tabular-nums ${
                  pos ? "text-sky-600 dark:text-sky-400" : "text-indigo-600 dark:text-indigo-400"
                }`}
              >
                {pos ? "+" : ""}
                {Number(weight).toFixed(4)}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
