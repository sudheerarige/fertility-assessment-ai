export default function FormField({
  label,
  name,
  value,
  onChange,
  type = "number",
  step = "any",
  min,
  max,
  unit,
  hint,
  options,
  required = false,
  placeholder,
}) {
  return (
    <div>
      <div className="flex items-center justify-between mb-1.5">
        <label htmlFor={name} className="text-xs font-semibold text-ink uppercase tracking-wide">
          {label} {required && <span className="text-rose-500">*</span>}
        </label>
        {unit && (
          <span className="text-[11px] font-medium px-2 py-0.5 rounded-full bg-subtle text-blue-700 dark:text-sky-300 border border-line">
            {unit}
          </span>
        )}
      </div>

      {options ? (
        <select
          id={name}
          name={name}
          value={value}
          onChange={onChange}
          className="w-full rounded-lg border border-line bg-surface px-3 py-2 text-sm text-ink focus:outline-none focus:ring-2 focus:ring-blue-500/40"
        >
          {options.map((opt) => {
            const val = typeof opt === "object" ? opt.value : opt;
            const lbl = typeof opt === "object" ? opt.label : opt;
            return (
              <option key={val} value={val}>
                {lbl}
              </option>
            );
          })}
        </select>
      ) : (
        <input
          id={name}
          name={name}
          type={type}
          step={step}
          min={min}
          max={max}
          value={value}
          onChange={onChange}
          required={required}
          placeholder={placeholder || "Leave blank for cohort median imputation"}
          className="w-full rounded-lg border border-line bg-surface px-3 py-2 text-sm text-ink placeholder:text-soft/60 focus:outline-none focus:ring-2 focus:ring-blue-500/40"
        />
      )}

      {hint && <p className="text-[11px] text-soft mt-1">{hint}</p>}
    </div>
  );
}
