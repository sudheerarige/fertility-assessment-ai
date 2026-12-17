# Fertility Assessment AI – Intelligent Fertility & Infertility Prediction System

> **IMPORTANT DISCLAIMER:** This application is a **research and clinical decision-support prototype** based on the IEEE research paper *"Explainable Multimodal Machine Learning Framework for Fertility Outcome Prediction Combining Clinical Biomarkers and Reproductive Imaging"*. Tabular models are trained on **synthetic cohorts** (`n = 1,500` per scope) and are **not** medically validated for clinical infertility diagnosis or pregnancy probability prediction.

---

## Architecture Overview

```
fertility-assessment-ai/
├── README.md
├── backend/
│   ├── app.py                     # FastAPI entry point (primary)
│   ├── flask_app.py               # Flask WSGI runner sharing exact services
│   ├── config.py                  # Env vars (DATABASE_URL, JWT_SECRET_KEY, upload/retention limits)
│   ├── requirements.txt           # Full Python dependencies
│   ├── auth/security.py           # PBKDF2-SHA256 hashing, HMAC-SHA256 JWT, RBAC & PII masking
│   ├── database/
│   │   ├── db.py                  # SQLAlchemy ORM (SQLite/MySQL) + sqlite3 fallback
│   │   └── schema.sql             # Production MySQL DDL
│   ├── preprocessing/
│   │   ├── clean.py               # Physiological bounds validation & median imputation
│   │   ├── encode.py              # 16-feature couple vector + 14-feature female + 11-feature male
│   │   └── scaler.py              # StandardScaler loader
│   ├── models/
│   │   ├── train_models.py        # Synthetic cohort generator & RF + XGBoost/GBDT trainer
│   │   ├── clinical_predictor.py  # Scope prediction + 95% RF tree CI uncertainty
│   │   └── image_model.py         # Keras cnn_model.h5 loader (strictly unavailable if absent)
│   ├── explainability/
│   │   ├── shap_utils.py          # SHAP TreeExplainer + batched Shapley fallback
│   │   ├── lime_utils.py          # LIME TabularExplainer + local Ridge surrogate fallback
│   │   └── gradcam.py             # Keras Conv2D Grad-CAM (disabled if cnn_model.h5 absent)
│   ├── services/
│   │   ├── assessment_service.py  # Female, Male, Couple-level inference & late fusion
│   │   ├── api_handlers.py        # Shared REST handlers, upload verification & RBAC
│   │   └── pdf_report.py          # ReportLab / Matplotlib A4 multi-page PDF generator
│   └── tests/test_end_to_end.py   # End-to-end pytest verification suite
└── frontend/
    ├── package.json               # React 19, Vite, Tailwind CSS v4, Framer Motion, Recharts, Lucide
    └── src/
        ├── pages/                 # Home, About, Login, Dashboard, Female/Male/Couple Forms, Results, XAI, History, Settings
        ├── components/            # RiskGauge, ShapChart, LimePanel, ImageAnalysisCard, FormField, etc.
        └── services/api.js        # Axios client with Bearer JWT interceptor
```

---

## Key Capabilities

1. **Three Clinical Assessment Pathways:**
   - **Female Assessment (14 features):** Age, BMI, infertility duration, menstrual cycle regularity, AMH, FSH, LH, Estradiol, AFC, PCOS, endometriosis, diabetes, prior IVF, smoking status.
   - **Male Assessment (11 features):** Age, BMI, infertility duration, sperm concentration, progressive motility, total motility, strict morphology, semen volume (WHO 6th Edition context), diabetes, smoking status, prior reproductive issues.
   - **Integrated Couple-Level Assessment (16-feature IEEE vector + sub-scores):** Evaluates female and male sub-profiles alongside the 16-feature couple model and optional reproductive imaging.
2. **Safety-First Multimodal Imaging:**
   - Validates extensions (`.jpg`, `.jpeg`, `.png`, `.bmp`), file size (≤ 10 MB), and binary image headers via Pillow, preprocessing to `128×128×3` RGB.
   - Fuses `0.35 RF + 0.35 Secondary + 0.30 CNN` **only** when trained Keras weights (`backend/models/artifacts/cnn_model.h5`) are loaded. When absent, images are never fused using heuristic statistics and placeholder heatmaps are never shown as medical diagnosis.
3. **Explainable AI & A4 PDF Reports:**
   - SHAP attributions, LIME local rules, Grad-CAM status, 95% estimator uncertainty intervals, and downloadable 2-page A4 PDF clinical summaries.
4. **Security & Privacy:**
   - PBKDF2-HMAC-SHA256 salted password hashing, JWT authentication, role-based access (`clinician`, `researcher` with masked patient PII, `admin`), consent tracking, and record deletion.

---

## Setup & Execution

### 1. Backend Setup

```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

# Train Female, Male, and Couple prototype models (synthetic cohorts)
python models/train_models.py

# Run FastAPI server (primary)
uvicorn app:app --reload --host 0.0.0.0 --port 8000

# Alternative lightweight WSGI runner (if FastAPI/Uvicorn is not installed)
python flask_app.py
```

### 2. MySQL Production Configuration (Optional)

By default, the backend uses local SQLite (`backend/database/fertility_assessment_ai.db`). To use MySQL:

```bash
export DATABASE_URL="mysql+pymysql://user:password@localhost:3306/fertility_assessment_ai"
export JWT_SECRET_KEY="replace-with-strong-random-secret"
```

Then run `backend/database/schema.sql` or allow SQLAlchemy `init_db()` to initialize tables on startup.

### 3. Frontend Setup (Requires Node.js >= 18)

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Open `http://localhost:5173`.

### 4. Running Automated Backend Tests

```bash
cd backend
pytest tests/test_end_to_end.py -v
```
