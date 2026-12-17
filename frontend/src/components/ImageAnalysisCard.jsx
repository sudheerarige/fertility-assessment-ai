import { useRef, useState } from "react";
import { UploadCloud, Image as ImageIcon, AlertCircle, CheckCircle2 } from "lucide-react";
import { uploadMedicalImage, getErrorMessage } from "../services/api.js";

const TYPES = [
  { value: "ultrasound", label: "Pelvic / Ovarian Ultrasound" },
  { value: "embryo", label: "Embryo Microscopy" },
  { value: "semen", label: "Semen Microscopy" },
];

export default function ImageAnalysisCard({ onUploaded }) {
  const inputRef = useRef(null);
  const [imageType, setImageType] = useState("ultrasound");
  const [previewUrl, setPreviewUrl] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadResult, setUploadResult] = useState(null);
  const [error, setError] = useState("");

  const handleFile = async (file) => {
    if (!file) return;
    setError("");
    setUploadResult(null);
    const allowed = [".jpg", ".jpeg", ".png", ".bmp"];
    const ext = file.name.slice(file.name.lastIndexOf(".")).toLowerCase();
    if (!allowed.includes(ext)) {
      setError(`Unsupported file type (${ext}). Allowed formats: JPG, PNG, BMP.`);
      return;
    }
    setPreviewUrl(URL.createObjectURL(file));
    setUploading(true);
    try {
      const res = await uploadMedicalImage(imageType, file);
      setUploadResult(res.data);
      onUploaded?.(res.data);
    } catch (err) {
      setError(getErrorMessage(err, "Image upload failed."));
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="bg-surface rounded-2xl border border-line p-6 shadow-sm space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h3 className="text-base font-bold text-ink">Reproductive Medical Image Upload (Optional)</h3>
          <p className="text-xs text-soft">
            Supports ultrasound, embryo, and semen microscopy images (JPG, PNG, BMP up to 10 MB).
          </p>
        </div>
        <select
          value={imageType}
          onChange={(e) => setImageType(e.target.value)}
          className="rounded-lg border border-line bg-canvas px-3 py-1.5 text-xs font-semibold text-ink"
        >
          {TYPES.map((t) => (
            <option key={t.value} value={t.value}>{t.label}</option>
          ))}
        </select>
      </div>

      <div
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => {
          e.preventDefault();
          handleFile(e.dataTransfer.files?.[0]);
        }}
        onClick={() => inputRef.current?.click()}
        className="border-2 border-dashed border-line hover:border-blue-500 rounded-xl p-6 text-center cursor-pointer transition-colors bg-subtle/30"
      >
        <input
          ref={inputRef}
          type="file"
          accept=".jpg,.jpeg,.png,.bmp"
          className="hidden"
          onChange={(e) => handleFile(e.target.files?.[0])}
        />
        <UploadCloud className="w-8 h-8 mx-auto text-blue-600 dark:text-sky-400 mb-2" />
        <p className="text-sm font-semibold text-ink">
          {uploading ? "Validating & preprocessing image..." : "Drag & drop reproductive image or click to browse"}
        </p>
        <p className="text-xs text-soft mt-1">
          Preprocessed to 128x128x3 RGB; fused only if trained Keras CNN weights (cnn_model.h5) are loaded.
        </p>
      </div>

      {error && (
        <div className="flex items-center gap-2 text-xs text-rose-700 bg-rose-50 dark:bg-rose-950/40 dark:text-rose-300 border border-rose-200 dark:border-rose-800 rounded-lg p-3">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {previewUrl && uploadResult && (
        <div className="grid sm:grid-cols-3 gap-4 items-center rounded-xl border border-line p-4 bg-canvas">
          <img
            src={previewUrl}
            alt="Uploaded medical scan preview"
            className="w-full h-32 object-cover rounded-lg border border-line"
          />
          <div className="sm:col-span-2 space-y-1.5 text-xs">
            <div className="flex items-center gap-1.5 font-bold text-ink">
              <CheckCircle2 className="w-4 h-4 text-emerald-600" />
              <span>{uploadResult.filename}</span>
            </div>
            <p className="text-soft">
              Dimensions: <strong className="text-ink">{uploadResult.preview_analysis?.original_dimensions}</strong> → 128x128x3 RGB
            </p>
            <p className="text-soft">
              CNN Status:{" "}
              <span className="font-semibold text-indigo-600 dark:text-indigo-400">
                {uploadResult.preview_analysis?.cnn_available
                  ? `Trained CNN Active (${(uploadResult.preview_analysis.cnn_score * 100).toFixed(1)}%)`
                  : "CNN Weights Unavailable (Quality Verification Only)"}
              </span>
            </p>
            <p className="text-[11px] text-soft">{uploadResult.preview_analysis?.summary}</p>
          </div>
        </div>
      )}
    </div>
  );
}
