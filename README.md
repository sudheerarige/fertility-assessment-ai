# Fertility Assessment AI — Intelligent Fertility & Infertility Prediction System

An end-to-end, explainable multimodal clinical decision-support web platform for **Female**, **Male**, and **Integrated Couple-Level** fertility risk assessment. Built with **React 19 + Tailwind CSS + Recharts** on the frontend, **FastAPI / Flask + SQLAlchemy** on the backend, and **Random Forest + XGBoost/Gradient Boosting + Keras CNN + SHAP / LIME / Grad-CAM + ReportLab A4 PDF** reporting.

> **Important Medical & Research Disclaimer:**  
> This application is a **research and clinical decision-support prototype**, **not** a medically validated infertility diagnosis system or pregnancy probability predictor. The bundled clinical ML models are trained on **synthetic prototype cohorts** (`n = 1,500` per scope). Always consult a qualified reproductive endocrinologist or urologist for clinical evaluation.

---

## Repository Structure

```text
fertility-assessment-ai/
├── README.md                                  # Project documentation & setup guide
├── .gitignore                                 # Git ignore rules (venv, node_modules, .env, *.db)
├── render.yaml                                # One-click Render Blueprint deployment config
├── start_website.bat                          # One-click Windows single-link launcher (localhost:8000)
├── presentation/                              # Project presentation slides (.pptx & .pdf)
│   ├── Fertility_Assessment_AI_Presentation.pptx
│   └── Fertility_Assessment_AI_Presentation.pdf
├── backend/
│   ├── app.py                                 # Primary FastAPI REST server + SPA static host
│   ├── flask_app.py                           # Lightweight Flask WSGI runner sharing exact services
│   ├── config.py                              # Environment settings (DB URL, JWT secret, upload limits)
│   ├── requirements.txt                       # Python dependencies
│   ├── auth/security.py                       # PBKDF2-SHA256 hashing, HMAC-SHA256 JWT, RBAC & PII masking
│   ├── database/
│   │   ├── db.py                              # SQLAlchemy ORM (SQLite/MySQL) + sqlite3 fallback
│   │   └── schema.sql                         # Production MySQL DDL (users, patients, assessments, audit_logs)
│   ├── preprocessing/
│   │   ├── clean.py                           # Physiological bounds validation & median imputation
│   │   ├── encode.py                          # Categorical encoding & 16/14/11-feature order definitions
│   │   └── scaler.py                          # StandardScaler inference loader
│   ├── models/
│   │   ├── train_models.py                    # Synthetic cohort trainer & model_manifest.json generator
│   │   ├── clinical_predictor.py              # Scope inference + 95% Random Forest estimator CI
│   │   ├── image_model.py                     # Keras CNN loader (safely disabled if cnn_model.h5 absent)
│   │   └── artifacts/                         # Pre-trained .pkl models, medians, backgrounds & manifest
│   ├── explainability/
│   │   ├── shap_utils.py                      # SHAP TreeExplainer + batched Monte Carlo Shapley fallback
│   │   ├── lime_utils.py                      # LIME TabularExplainer + local Ridge surrogate fallback
│   │   └── gradcam.py                         # Keras Conv2D Grad-CAM (disabled without trained CNN weights)
│   ├── services/
│   │   ├── assessment_service.py              # Female, Male & Couple evaluation + weighted late fusion
│   │   ├── api_handlers.py                    # Shared HTTP handlers, upload validation & RBAC guards
│   │   └── pdf_report.py                      # ReportLab / Matplotlib multi-page A4 PDF generator
│   └── tests/
│       └── test_end_to_end.py                 # End-to-end pytest integration suite
└── frontend/
    ├── package.json                           # React 19, Vite, Tailwind CSS v4, Framer Motion, Recharts, Lucide
    ├── vite.config.js
    ├── .env.example
    └── src/
        ├── App.jsx                            # Router & protected clinical routes
        ├── context/                           # AuthContext (JWT) & ThemeContext (Light/Dark mode)
        ├── services/api.js                    # Axios client with Bearer interceptor & single-origin support
        ├── layouts/                           # PublicLayout & DashboardLayout
        ├── components/                        # RiskGauge, ShapChart, LimePanel, ImageAnalysisCard, FormField
        └── pages/                             # Home, About, Login, Dashboard, Female/Male/Couple Forms, Results, XAI, History, Settings
```

---

## Key Features

### 1. Three Clinical Assessment Pathways
- **Female Fertility Assessment (14 features):** Age, BMI, infertility duration, menstrual cycle regularity, AMH, FSH, LH, Estradiol ($E_2$), Antral Follicle Count (AFC), PCOS, endometriosis, diabetes, prior IVF history, and smoking status.
- **Male Fertility Assessment (11 features):** Age, BMI, infertility duration, sperm concentration, progressive motility, total motility, strict morphology, semen volume (with **WHO 6th Edition** reference context), diabetes, smoking status, and prior reproductive history.
- **Integrated Couple-Level Assessment (16-feature vector + sub-scores):** Evaluates individual female and male sub-profiles alongside the combined 16-feature clinical vector and partner interaction notes.

### 2. Multimodal AI & Safety-First Medical Imaging
- **Tabular Models:** `RandomForestClassifier` (300 trees, `max_depth=8`) paired with `XGBClassifier` (or `GradientBoostingClassifier` fallback when `xgboost` is unavailable).
- **Medical Image Pipeline:** Supports drag-and-drop upload of **ultrasound**, **embryo**, and **semen microscopy** scans (`.jpg`, `.jpeg`, `.png`, `.bmp`, `<= 10 MB`), validated with Pillow and preprocessed to `128x128x3` RGB.
- **Strict Non-Fabrication Guard:** Weighted late fusion (`0.35 RF + 0.35 Secondary + 0.30 CNN`) and `tf.GradientTape` Grad-CAM execute **only** when trained Keras weights (`backend/models/artifacts/cnn_model.h5`) are present. Otherwise, `cnn_score` remains `null` and placeholder heatmaps or image statistics are never fused or presented as medical diagnosis.

### 3. Explainable AI (XAI) & A4 PDF Reports
- **SHAP:** Global feature importance and per-patient biomarker contribution charts.
- **LIME:** Top-8 local patient-specific threshold rules.
- **Uncertainty Quantification:** Displays 95% Random Forest tree dispersion intervals and ensemble disagreement.
- **Downloadable A4 PDFs:** Multi-page clinic-ready reports with biomarker tables, SHAP charts, LIME rules, imaging status, suggested specialist follow-ups, and disclaimers.

### 4. Security, Privacy & Persistence
- PBKDF2-HMAC-SHA256 salted password hashing and HMAC-SHA256 JWT authentication.
- Role-Based Access Control (`clinician`, `researcher` with masked patient PII, `admin`).
- Privacy consent tracking, configurable retention window, and record deletion (`DELETE /api/assessments/{id}`, `DELETE /api/patients/{id}`).
- SQLAlchemy ORM supporting **SQLite** (zero-setup local) and **MySQL** (`schema.sql` for production).

---

## Quick Start (Local Windows — One-Click Single Link)

> **Prerequisites:** Python `>= 3.10` and Node.js `>= 18`.

### Option 1: One-Click Launcher (`http://localhost:8000`)
Double-click **`start_website.bat`** at the repository root. On the first run it installs frontend packages, builds `frontend/dist/`, starts the unified server on `http://localhost:8000`, and opens your browser automatically.

### Option 2: Manual Setup (Development Mode)

**1. Backend (Terminal #1):**
```bat
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python models\train_models.py
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```
*(Or run `python flask_app.py` directly using the lightweight Flask runner.)*

**2. Frontend (Terminal #2):**
```bat
cd frontend
copy .env.example .env
npm install
npm run dev
```
Open **`http://localhost:5173`** (or **`http://localhost:8000`** when using `npm run build`).

---

## Running Automated Tests

```bat
cd backend
python -m pytest tests\test_end_to_end.py -v
```

---

## Cloud Deployment

### Option A: Single-Service Deploy on Render (`render.yaml`)
1. Push this repository to GitHub (do **not** commit a `frontend/.env` pointing to `localhost`).
2. In [render.yaml](render.yaml), Render automatically installs Python & Node dependencies, trains the prototype models, builds the React bundle, and launches `uvicorn app:app` as a single web service.
3. For persistent cloud storage across restarts, configure `DATABASE_URL` in Render's Environment settings (e.g., `mysql+pymysql://user:password@host:3306/fertility_assessment_ai`).

### Option B: Frontend on Vercel + Backend on Render
1. Deploy the backend on Render (or Railway) using `backend/` (`uvicorn app:app --host 0.0.0.0 --port $PORT`).
2. In Vercel (`vercel.com/new`), import **`sudheerarige/fertility-assessment-ai`**, set **Root Directory** to `frontend`, Framework Preset to **Vite**, and add Environment Variable `VITE_API_BASE_URL` pointing to your deployed backend URL. (`frontend/vercel.json` handles React Router SPA rewrites automatically.)

---

## REST API Reference

| Method & Endpoint | Description |
|---|---|
| `GET /api/health`, `GET /api/system/status` | Service health & prototype/CNN availability manifest |
| `POST /api/auth/register`, `POST /api/auth/login` | Account registration (with consent) & JWT sign-in |
| `GET /api/auth/me`, `PUT /api/auth/privacy` | Current user profile, consent & data-retention update |
| `GET /api/dashboard/summary` | Aggregate counts, risk distribution & recent assessments |
| `POST /api/upload/image` | Secure validated upload for `ultrasound`, `embryo`, or `semen` |
| `POST /api/assessments/female` | Run Female Fertility Assessment |
| `POST /api/assessments/male` | Run Male Fertility Assessment (WHO 6th Ed. context) |
| `POST /api/assessments/couple` | Run Integrated Couple-Level Assessment (+ optional image) |
| `POST /api/assessments/seed-samples` | Load 3 clearly labeled `[SYNTHETIC SAMPLE]` demo cases |
| `GET /api/assessments`, `GET/DELETE /api/assessments/{id}` | Search/filter history, retrieve or delete assessment |
| `GET /api/reports/{id}/pdf` | Download multi-page A4 PDF clinical decision-support report |
