import axios from "axios";

const isViteDev = typeof window !== "undefined" && window.location.port === "5173";
export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || (isViteDev ? "http://localhost:8000" : "");

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
});

api.interceptors.request.use((cfg) => {
  const token = localStorage.getItem("fertility_ai_token");
  if (token) {
    cfg.headers.Authorization = `Bearer ${token}`;
  }
  return cfg;
});

export const getErrorMessage = (err, fallback = "An unexpected error occurred.") => {
  return err?.response?.data?.detail || err?.message || fallback;
};

// System & Auth
export const getSystemStatus = () => api.get("/api/system/status");
export const registerUser = (data) => api.post("/api/auth/register", data);
export const loginUser = (data) => api.post("/api/auth/login", data);
export const fetchCurrentUser = () => api.get("/api/auth/me");
export const updatePrivacySettings = (data) => api.put("/api/auth/privacy", data);

// Dashboard & Patients
export const getDashboardSummary = () => api.get("/api/dashboard/summary");
export const listPatients = () => api.get("/api/patients");
export const deletePatient = (id) => api.delete(`/api/patients/${id}`);

// Image Upload
export const uploadMedicalImage = (imageType, file) => {
  const formData = new FormData();
  formData.append("file", file);
  return api.post(`/api/upload/image?image_type=${encodeURIComponent(imageType)}`, formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
};

// Assessments
export const runFemaleAssessment = (payload) => api.post("/api/assessments/female", payload);
export const runMaleAssessment = (payload) => api.post("/api/assessments/male", payload);
export const runCoupleAssessment = (payload) => api.post("/api/assessments/couple", payload);
export const seedSampleAssessments = () => api.post("/api/assessments/seed-samples");
export const listAssessments = (params = {}) => api.get("/api/assessments", { params });
export const getAssessment = (id) => api.get(`/api/assessments/${id}`);
export const deleteAssessment = (id) => api.delete(`/api/assessments/${id}`);

// PDF Report Download
export const downloadReportPdf = async (assessmentId) => {
  const res = await api.get(`/api/reports/${assessmentId}/pdf`, { responseType: "blob" });
  const url = window.URL.createObjectURL(new Blob([res.data], { type: "application/pdf" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = `fertility_report_${assessmentId}.pdf`;
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => window.URL.revokeObjectURL(url), 10000);
};

export default api;
