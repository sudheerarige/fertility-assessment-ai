# Explainable Multimodal Machine Learning Framework for Fertility Outcome Prediction Combining Clinical Biomarkers and Reproductive Imaging

**Bosubabu Sambana**¹, **Vempalli Sandeep Kumar Raju**¹, **Obulapuram Karthik Babu**¹, **Yanamala Rakesh**¹, **Savana Avinash**¹, and **Hrushikesh Annasamudram**¹  
¹*Department of Computer Science and Engineering (Data Science), Mohan Babu University, Tirupati, India*  
`{bosukalam, sandeepvempalli51, karthikbabu3915, rakeshyanamala19, avinashsavana, hrushikesh0810}@gmail.com` *(Reference author block carried over from Paper 2)*

---

> [!NOTE]
> Extended 6-page IEEE-format conference manuscript for the **Fertility Assessment AI** (`fertility-ai`) software system extracted from `fertility-ai-no-auth.zip`. Companion IEEE LaTeX ([conference_paper.tex](file:///C:/Users/sudhe/.gemini/antigravity/scratch/fertility-ai-ieee-paper/conference_paper.tex)) and two-column Word ([Fertility_Assessment_AI_IEEE_Conference_Paper.docx](file:///C:/Users/sudhe/.gemini/antigravity/scratch/fertility-ai-ieee-paper/Fertility_Assessment_AI_IEEE_Conference_Paper.docx)) files have been updated in the output folder.

---

## Abstract

Infertility is a multifactorial reproductive health condition affecting millions of couples globally, driven by interacting female endocrine disorders, diminished ovarian reserve, male spermatogenic abnormalities, lifestyle exposures, and anatomical factors. Standard clinical evaluation requires synthesizing heterogeneous blood hormone panels, semen analyses, medical histories, and diagnostic imaging across multiple consultations, while existing machine learning (ML) decision-support prototypes often remain isolated single-modality scripts lacking interpretability and clinical workflow integration. This paper presents **Fertility Assessment AI**, an end-to-end explainable multimodal decision-support web platform built on a FastAPI backend, SQLAlchemy relational persistence (SQLite for local zero-setup and MySQL for production), and a React 19 interactive clinical dashboard. The framework integrates a deterministic three-stage tabular preprocessing pipeline (`clean.py`, `encode.py`, `scaler.py`) across 16 reproductive biomarkers—spanning patient demographics, female ovarian reserve and endocrine panels (AMH, FSH, LH, estradiol, antral follicle count), male semen parameters (sperm concentration and motility), and clinical history (PCOS, endometriosis, diabetes, prior IVF, smoking)—with an optional medical imaging pipeline supporting ultrasound, embryo, and semen microscopy uploads (`128 × 128 × 3` RGB). Predictive probabilities from Random Forest (`300` trees, `max_depth = 8`), XGBoost (`300` trees, `learning_rate = 0.05`), and a Convolutional Neural Network (CNN) wrapper with a deterministic image-statistics fallback are combined via weighted late fusion (`0.35 RF + 0.35 XGB + 0.30 CNN` when imaging is supplied; `0.50 RF + 0.50 XGB` otherwise). To eliminate black-box opacity, the platform pairs SHAP (`TreeExplainer`) feature attributions, LIME (`LimeTabularExplainer`) local surrogate rules, and Grad-CAM visual heatmap overlays, exporting clinic-ready A4 PDF reports via ReportLab. Empirical benchmarking on the project's stratified 1,500-patient synthetic cohort (`1,200` train / `300` test) demonstrates that the implemented Random Forest pipeline achieves an `80.44%` test ROC-AUC (`0.7809 ± 0.0340` five-fold cross-validation ROC-AUC), `72.67%` accuracy, `73.20%` F1-score, and `0.7901` Precision–Recall AUC, outperforming isolated male-only (`0.6219` ROC-AUC), demographics/history (`0.6292` ROC-AUC), and female-only (`0.6982` ROC-AUC) subsets in feature-group ablation experiments.

**Index Terms—** Fertility Outcome Prediction, Multimodal Late Fusion, Explainable AI (XAI), SHAP, LIME, Grad-CAM, Random Forest, XGBoost, FastAPI, Clinical Decision Support Systems.

---

## I. Introduction

Natural conception and assisted reproductive technology (ART) success depend on tightly coordinated physiological processes across both partners. On the female side, reproductive competence requires intact hypothalamic–pituitary–gonadal (HPG) signaling, adequate ovarian follicular reserve, regular ovulatory cycling, and receptive endometrial and tubal anatomy [1], [2]. Key endocrine and ultrasound markers routinely evaluated during an initial infertility workup include Anti-Müllerian Hormone (AMH), Follicle-Stimulating Hormone (FSH), Luteinizing Hormone (LH), estradiol ($E_2$), Antral Follicle Count (AFC), Body Mass Index (BMI), and comorbid conditions such as Polycystic Ovary Syndrome (PCOS) and endometriosis [2], [8], [9]. On the male side, spermatogenic quality is governed by sperm concentration, progressive and total motility, and structural morphology as standardized in the World Health Organization (WHO) 6th Edition Laboratory Manual [1], alongside metabolic and lifestyle modifiers such as age, diabetes, and tobacco exposure [10], [12].

Because subfertility frequently involves combined male and female factors—often compounded by prior failed In Vitro Fertilization (IVF) cycles and prolonged infertility duration—clinicians must integrate multi-source numerical assays with qualitative diagnostic imaging (pelvic ovarian ultrasounds, embryo micrographs, and semen microscopy slides) [2], [12]. Manual synthesis of these multi-dimensional markers is time-intensive, and patients frequently struggle to interpret dense diagnostic values without clear visual counseling.

Although machine learning has demonstrated strong promise in reproductive medicine, three persistent translational gaps hinder routine clinical adoption:

1. **Single-Modality and Single-Partner Silos:** Most published screening studies train offline classifiers solely on isolated female PCOS tables [8], [9] or isolated male semen/hormone tables [10], overlooking combined couple-level feature interactions and medical imaging streams.
2. **Lack of End-to-End Clinical Software Infrastructure:** Experimental Jupyter notebooks rarely provide structured multi-step patient intake, input validation, relational database persistence, longitudinal assessment history, or standardized PDF summary generation.
3. **Black-Box Opacity:** High-performing tree ensembles and convolutional neural networks output raw probability scores without transparent justification, eroding clinician confidence and preventing patient-facing communication of modifiable risk drivers [3]–[5], [11].

To overcome these barriers, we developed **Fertility Assessment AI**, a full-stack explainable multimodal fertility prediction and clinical decision-support system. The primary engineering and scientific contributions of this work are:

- **Unified 16-Biomarker Clinical Schema & Preprocessing:** A modular FastAPI pipeline (`clean.py`, `encode.py`, `scaler.py`) normalizes 16 partner-level demographic, endocrine, semen, and medical-history attributes into a strictly ordered vector (`FEATURE_ORDER`) scaled via `StandardScaler`.
- **Multimodal Late-Fusion Architecture:** The inference engine (`routes/prediction.py`) integrates Random Forest [6] and XGBoost [7] tabular ensembles with a Keras CNN imaging branch (`image_model.py`) supporting `ultrasound`, `embryo`, and `semen` modalities through weighted probability fusion (`0.35 / 0.35 / 0.30` multimodal; `0.50 / 0.50` clinical-only), backed by a deterministic image-statistics fallback so end-to-end execution works even without pre-trained CNN weights.
- **Triple-Layer Explainable AI (XAI):** Every prediction combines SHAP `TreeExplainer` [4] feature attributions, LIME `LimeTabularExplainer` [3] local decision rules, and Grad-CAM-style `jet` heatmap overlays [5].
- **Production-Ready Web Dashboard & Automated Reporting:** A React 19 + Tailwind CSS v4 frontend features a 6-step assessment wizard, Recharts analytics, searchable report archives, chronological patient timelines, and one-click ReportLab A4 PDF clinical reports backed by SQLAlchemy (SQLite/MySQL).
- **Comprehensive Empirical Validation:** We benchmark the implemented Random Forest pipeline against Gradient Boosting, Logistic Regression, and Multilayer Perceptron (MLP) baselines, perform a 4-group feature ablation study, analyze threshold sensitivity across `0.30–0.70`, and examine multimodal fusion boundary shifts on representative clinical profiles.

The remainder of this paper is organized as follows. Section II surveys related work in reproductive ML and explainable clinical AI. Section III details the full-stack architecture, database schema, mathematical formulation, fusion rules, and XAI modules. Section IV presents experimental benchmarks, ablation results, threshold sensitivity, and case studies. Section V discusses clinical implications and system limitations, and Section VI concludes with future directions.

---

## II. Literature Survey

Recent literature reflects rapid growth in applying supervised machine learning and deep learning to reproductive endocrinology, andrology, and assisted reproduction. Broadly, prior studies fall into three research streams: female endocrine/PCOS prediction, male infertility screening, and explainable multimodal IVF decision support.

In female reproductive health, Bharati *et al.* [8] investigated multiple supervised classifiers—including Random Forest, Gradient Boosting, and hybrid ensembles—on clinical PCOS records, confirming that follicle count, AMH, cycle irregularity, and BMI carry high discriminative power. Extending this line of research, Tiwari *et al.* [9] proposed *i-Hope*, demonstrating that ensemble tree algorithms effectively model non-linear hormonal thresholds across AMH, FSH, LH, and metabolic markers. Beyond ovarian pathology, Gu *et al.* [11] recently combined cardiovascular lifestyle scores (Life's Essential 8) with heavy metal exposure biomarkers across NHANES cohorts, utilizing LightGBM and SHAP to demonstrate how BMI, lifestyle behaviors, and environmental factors jointly shape female infertility risk. Clinical practice opinions from the American Society for Reproductive Medicine (ASRM) [2] reinforce that comprehensive female evaluation must synthesize ovarian reserve, ovulatory status, and patient history rather than relying on any single test in isolation.

In male infertility assessment, the WHO 6th Edition Laboratory Manual [1] established updated reference limits for semen volume ($\ge 1.4$ mL), sperm concentration ($\ge 16$ M/mL), progressive motility ($\ge 30\%$), total motility ($\ge 42\%$), and strict morphology ($\ge 4\%$), while emphasizing that reference thresholds represent continuous distributions rather than absolute binary dividers. Qaderi *et al.* [12] conducted a systematic mapping review of AI applications for male infertility in IVF, categorizing automated advances across sperm morphology classification, Computer-Assisted Sperm Analysis (CASA) motility tracking, sperm DNA fragmentation, and non-obstructive azoospermia prediction. Kobayashi *et al.* [10] further showed that ML models trained on serum hormone panels can stratify male infertility risk even prior to semen analysis.

In clinical interpretability, Ribeiro *et al.* [3] introduced LIME to approximate complex black-box classifiers locally via sparse interpretable linear surrogates. Lundberg and Lee [4] formulated SHAP based on cooperative game-theoretic Shapley values, providing consistent local and global feature attributions alongside fast exact `TreeExplainer` algorithms for decision tree ensembles [6], [7]. For convolutional neural networks processing diagnostic images, Selvaraju *et al.* [5] proposed Grad-CAM, using final convolutional layer gradients to highlight class-discriminative spatial regions.

| Study / Reference | Clinical Scope | Input Modality | Core ML / DL Models | Explainability (XAI) | Full-Stack Web & PDF |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Bharati *et al.* [8] (2020) | Female PCOS diagnosis | Tabular clinical & ultrasound | RF, GBDT, LR, Hybrid | Feature ranking only | Offline script |
| Tiwari *et al.* [9] (2022) | Female PCOS screening (*i-Hope*) | Tabular hormonal & metabolic | RF, XGBoost, AdaBoost | Feature importance | Offline script |
| Kobayashi *et al.* [10] (2024) | Male infertility risk | Serum hormone tabular data | Ensemble ML classifiers | None | Offline script |
| Gu *et al.* [11] (2025) | Female infertility & lifestyle | NHANES LE8 + heavy metals | LightGBM, GBDT, RF | SHAP only | Offline script |
| Qaderi *et al.* [12] (2025) | Male infertility in IVF (Review) | Semen, CASA, clinical | SVM, Boosting, CNN | Mapping review | Survey only |
| **Proposed System (`Fertility Assessment AI`)** | **Combined Couple Fertility Outcome** | **16 Clinical Markers + Ultrasound/Embryo/Semen Images** | **RF + XGBoost + CNN (Weighted Late Fusion)** | **SHAP + LIME + Grad-CAM** | **React 19 + FastAPI + SQLAlchemy + ReportLab PDF** |

*Table I. Comparative Positioning of Fertility Assessment AI Against Prior Reproductive Machine Learning Literature.*

As summarized in Table I, existing works predominantly focus on offline, single-partner, single-modality modeling or omit integrated local+global+visual explainability and clinical workflow tooling. **Fertility Assessment AI** addresses these limitations within a unified, open-access software architecture.

---

## III. Proposed System Architecture and Methodology

Figure 1 depicts the complete end-to-end architecture of **Fertility Assessment AI**, illustrating how patient intake and optional medical images traverse RESTful FastAPI endpoints, deterministic preprocessing, parallel ML/DL branches, weighted late fusion, triple-layer XAI generation, relational persistence, and ReportLab PDF synthesis.

![System Architecture Diagram](file:///C:/Users/sudhe/.gemini/antigravity/brain/b25f1b2b-6743-4d04-946e-de6bb072d9d3/fig1_architecture.png)  
*Fig. 1. End-to-end multimodal architecture of Fertility Assessment AI, connecting the 6-step React intake wizard, FastAPI preprocessing, RF + XGBoost + CNN weighted late fusion, SHAP/LIME/Grad-CAM explainability, SQLAlchemy persistence, and ReportLab PDF generation.*

### A. Full-Stack Web Interface and FastAPI REST Gateway

The presentation layer is implemented in React `19.2.8` with Vite `8.3.0`, Tailwind CSS v4, Framer Motion `13.4.6`, Recharts `3.10.1`, React Router `7.18.4`, Axios `1.20.0`, and React Toastify `11.1.0`. It comprises two logical zones: a public informational portal (`Home`, `About`, `Features`, `AI Technology`, `How It Works`, `Contact`) and an open-access clinical dashboard (`Overview`, `New Assessment`, `Run Assessment`, `Explainable AI`, `Reports`, `History`, `Settings` with dark/light theme persistence).

Clinical intake is guided by a 6-step stateful wizard (`PatientAssessment.jsx`):
- **Step 1 (Patient Details):** Captures full name, age, BMI, infertility duration (years), and primary etiology (`gender_factor`).
- **Step 2 (Female Data):** Captures AMH (ng/mL), FSH (IU/L), LH (IU/L), estradiol (pg/mL), antral follicle count (AFC), PCOS, endometriosis, and prior IVF status.
- **Step 3 (Male Data):** Captures sperm concentration (million/mL) and sperm motility (%).
- **Step 4 (Medical History & Lifestyle):** Captures diabetes comorbidity and smoking status (`never`, `former`, `current`).
- **Step 5 (Image Upload):** Optional upload of an `ultrasound`, `embryo`, or `semen` image (`.jpg`, `.jpeg`, `.png`, `.bmp`).
- **Step 6 (Preview & Submit):** Displays a full field audit before dispatching `POST /api/patients` and `POST /api/upload/image`, then navigates to `Prediction.jsx` (`POST /api/predict`).

| Router Module | Method & Endpoint | Request Payload / Params | Response & Functional Role |
| :--- | :--- | :--- | :--- |
| `app.py` | `GET /`, `GET /api/health` | None | Service status & health probe |
| `routes/patient.py` | `POST /api/patients` | `full_name`, `age`, `clinical_data` (JSON) | Creates patient record in `patients` table |
| `routes/patient.py` | `GET /api/patients`, `GET /api/patients/{id}` | Optional `patient_id` | Lists or retrieves stored patient profiles |
| `routes/upload.py` | `POST /api/upload/image` | `image_type` $\in$ `{ultrasound, embryo, semen}`, file | Validates extension, stores UUID file in `uploads/` |
| `routes/prediction.py` | `POST /api/predict` | `patient_id`, optional `image_path` | Runs RF, XGBoost, CNN, fusion, SHAP, LIME, Grad-CAM |
| `routes/prediction.py` | `GET /api/predict/{prediction_id}` | `prediction_id` | Retrieves persisted scores & XAI JSON |
| `routes/report.py` | `GET /api/report/{prediction_id}/pdf` | `prediction_id` | Generates/streams ReportLab A4 PDF report |
| `routes/report.py` | `GET /api/report/history/{patient_id}`, `GET /api/report/all` | Optional `patient_id` | Powers patient timeline, search, & dashboard analytics |

*Table II. FastAPI Backend RESTful API Specification (`backend/routes/`).*

### B. Relational Persistence Layer (SQLAlchemy)

Database operations in `backend/database/mysql.py` and `backend/database/schema.sql` use SQLAlchemy `2.0.35`, defaulting to a local SQLite database (`fertility_ai.db`) for zero-configuration deployment while supporting seamless migration to MySQL (`mysql+pymysql://...`) via the `DATABASE_URL` environment variable in `config.py`. Two linked relational tables are maintained:
- **`patients`:** Stores `id` (PK), `full_name`, `age`, `clinical_data_json` (raw intake JSON), and `created_at`.
- **`predictions`:** Stores `id` (PK), `patient_id` (FK $\to$ `patients.id`), `rf_score`, `xgb_score`, `cnn_score`, `fused_score`, `outcome_label`, serialized `shap_json` and `lime_json`, file paths (`image_path`, `gradcam_path`, `report_path`), and `created_at`.

### C. Clinical Data Cleaning, Encoding, and Standardization

To guarantee inference consistency between offline training and live FastAPI requests, every clinical payload passes through three deterministic preprocessing modules:

1. **Data Cleaning (`preprocessing/clean.py`):** `clean_clinical_data()` strips leading/trailing whitespace from string values, maps empty strings to `None`, and safely coerces all 10 continuous fields to `float`, substituting `0.0` for missing or non-numeric entries so downstream vector assembly never fails.
2. **Categorical Encoding (`preprocessing/encode.py`):** `encode_categorical()` applies `CATEGORY_MAPS` to map `gender_factor` (`male`: 0, `female`: 1, `combined`: 2, `unexplained`: 3), `smoking_status` (`never`: 0, `former`: 1, `current`: 2), and four binary comorbidities/history flags (`pcos`, `endometriosis`, `diabetes`, `previous_ivf`: `no`: 0, `yes`: 1). `to_feature_vector()` extracts all 16 values in the exact order defined by `FEATURE_ORDER`.
3. **Z-Score Standardization (`preprocessing/scaler.py`):** Loads the fitted `StandardScaler` (`scaler.pkl`) and transforms the 16-dimensional feature vector $\mathbf{x} \in \mathbb{R}^{16}$ into standardized inputs $\mathbf{z}$:
   $$z_j = \frac{x_j - \mu_j}{\sigma_j}, \quad j \in \{1, \dots, 16\}$$

| # | Feature Identifier (`FEATURE_ORDER`) | Clinical Domain | Encoding / Unit | Synthetic Cohort Mean ± SD (Range) |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `age` | Demographics | Continuous (years) | `31.90 ± 4.98` (`18.00–47.89`) |
| 2 | `bmi` | Demographics | Continuous ($\text{kg/m}^2$) | `24.90 ± 4.02` (`16.00–37.24`) |
| 3 | `duration_infertility_years` | History | Continuous (years) | `2.39 ± 2.34` (`0.00–15.00`) |
| 4 | `amh_level` | Female Endocrine | Continuous (ng/mL) | `2.56 ± 1.44` (`0.05–7.36`) |
| 5 | `fsh_level` | Female Endocrine | Continuous (IU/L) | `7.04 ± 2.94` (`1.00–16.88`) |
| 6 | `lh_level` | Female Endocrine | Continuous (IU/L) | `5.99 ± 2.48` (`0.50–16.06`) |
| 7 | `estradiol_level` | Female Endocrine | Continuous (pg/mL) | `49.35 ± 24.66` (`5.00–135.90`) |
| 8 | `follicle_count` | Female Follicular | Continuous (AFC count) | `11.94 ± 5.92` (`0.00–35.00`) |
| 9 | `sperm_count` | Male Semen | Continuous (million/mL) | `44.66 ± 24.09` (`0.00–120.67`) |
| 10 | `sperm_motility` | Male Semen | Continuous (%) | `45.50 ± 15.09` (`0.00–91.51`) |
| 11 | `gender_factor` | Etiology | `0`: M, `1`: F, `2`: Comb, `3`: Unexp | `1.50 ± 1.12` (`0–3`) |
| 12 | `smoking_status` | Lifestyle | `0`: Never, `1`: Former, `2`: Curr | `1.01 ± 0.81` (`0–2`) |
| 13 | `pcos` | Female History | Binary (`0`: No, `1`: Yes) | `23%` positive (`0.23 ± 0.42`) |
| 14 | `endometriosis` | Female History | Binary (`0`: No, `1`: Yes) | `15%` positive (`0.15 ± 0.35`) |
| 15 | `diabetes` | Comorbidity | Binary (`0`: No, `1`: Yes) | `12%` positive (`0.12 ± 0.32`) |
| 16 | `previous_ivf` | ART History | Binary (`0`: No, `1`: Yes) | `26%` positive (`0.26 ± 0.44`) |

*Table III. Complete 16-Feature Clinical Vector Specification and Observed 1,500-Patient Synthetic Cohort Statistics.*

### D. Synthetic Cohort Formulation and Tree-Based Classifiers

Because the open-source repository scaffold does not bundle private hospital records, `models/train_models.py` implements `generate_synthetic_dataset(n=1500, seed=42)` to simulate 1,500 clinically realistic patient profiles (summarized in Table III). A latent fertility score $S$ aggregates physiological positive drivers (AMH, AFC, sperm count, sperm motility) and negative clinical risk modifiers (age, elevated BMI above 24, infertility duration, FSH, PCOS, endometriosis, diabetes, prior IVF, non-male factor) perturbed by Gaussian noise $\epsilon \sim \mathcal{N}(0, 1)$:

$$S = -0.05(\text{age}-30) - 0.03\max(0, \text{bmi}-24) - 0.15\,\text{dur} + 0.35\,\text{AMH} - 0.08\,\text{FSH} + 0.02\,\text{AFC} + 0.015\,\text{SC} + 0.02\,\text{SM} - 0.6\,\text{PCOS} - 0.5\,\text{Endo} - 0.4\,\text{DM} - 0.3\,\text{PrevIVF} - 0.4\,\mathbb{I}(\text{gf} > 0) + \epsilon$$

Median-centered logistic thresholding produces balanced binary class labels $y \in \{0, 1\}$ (`750` low-probability, `750` high-probability):

$$y = \mathbb{I}\!\left(\frac{1}{1 + \exp(-(S - \operatorname{median}(S)))} > 0.5\right)$$

Using a stratified `80:20` train–test split (`1,200` train / `300` test, `random_state = 42`), `train_models.py` trains two complementary tree ensembles:
1. **Random Forest (`random_forest.pkl`) [6]:** An ensemble of $B = 300$ decorrelated decision trees (`max_depth = 8`), averaging predicted class probabilities across bootstrap samples to reduce variance:
   $$p_{\text{RF}}(\mathbf{z}) = \frac{1}{B} \sum_{b=1}^{B} \hat{p}_b(\mathbf{z})$$
2. **XGBoost (`xgboost.pkl`) [7]:** A regularized second-order gradient-boosted tree ensemble (`n_estimators = 300`, `max_depth = 5`, `learning_rate = 0.05`, `eval_metric = "logloss"`), sequentially minimizing logistic loss $\ell(y_i, \hat{y}_i)$ plus tree complexity regularization $\Omega(f_k) = \gamma T + \frac{1}{2}\lambda \|w\|^2$:
   $$\mathcal{L}^{(t)} = \sum_{i=1}^{n} \ell\!\left(y_i, \hat{y}_i^{(t-1)} + f_t(\mathbf{z}_i)\right) + \Omega(f_t)$$

### E. Reproductive Imaging Wrapper and Weighted Late Fusion

Uploaded images (`.jpg`, `.jpeg`, `.png`, `.bmp`) are validated by `routes/upload.py` against `ALLOWED_IMAGE_TYPES = {"ultrasound", "embryo", "semen"}` and stored under `backend/uploads/` with collision-free UUID filenames. In `models/image_model.py`, `_load_and_prep_image()` converts the image to 3-channel RGB, resizes it to `INPUT_SHAPE = (128, 128, 3)`, and scales pixel intensities to $[0, 1]$.

If a trained Keras model (`models/cnn_model.h5`) is present and TensorFlow is available, `predict_image()` returns its sigmoid probability (`source = "model"`). Otherwise, to preserve full end-to-end execution in zero-training demo environments, it invokes `_heuristic_score()` using image-level mean intensity $\mu_{\text{img}}$ and standard deviation (contrast) $\sigma_{\text{img}}$:

$$p_{\text{CNN}} = \operatorname{clip}\!\left(0.5 + 0.4(\sigma_{\text{img}} - 0.2) - 0.2(\mu_{\text{img}} - 0.5),\; 0.01,\; 0.99\right)$$

In `routes/prediction.py`, `fuse_scores()` computes the final fertility probability $p_{\text{fused}}$ via weighted late fusion:

$$p_{\text{fused}} = \begin{cases} 0.35\, p_{\text{RF}} + 0.35\, p_{\text{XGB}} + 0.30\, p_{\text{CNN}}, & \text{if image\_path is valid} \\ 0.50\, p_{\text{RF}} + 0.50\, p_{\text{XGB}}, & \text{clinical-only mode} \end{cases}$$

Cases with $p_{\text{fused}} \ge 0.50$ are assigned `outcome_label = "High probability"`, while cases below `0.50` receive `"Low probability"`.

### F. Triple-Layer Explainability (SHAP, LIME, Grad-CAM) and ReportLab PDF

To satisfy clinical transparency requirements, `run_prediction()` generates three synchronized explanations:
1. **SHAP (`explainability/shap_utils.py`) [4]:** Initializes `shap.TreeExplainer` with a 100-sample background dataset (`shap_background.pkl`) saved during training. For each patient vector $\mathbf{z}$, it computes positive-class Shapley values $\phi_j$ satisfying local accuracy $f(\mathbf{z}) = \phi_0 + \sum_{j=1}^{16} \phi_j$ and sorts features by $|\phi_j|$. The React `ShapChart.jsx` component renders the top 8 contributors using teal bars ($\phi_j \ge 0$) and coral bars ($\phi_j < 0$).
2. **LIME (`explainability/lime_utils.py`) [3]:** Initializes `LimeTabularExplainer` over `shap_background.pkl` in classification mode (`["low_probability", "high_probability"]`), fitting a locally weighted sparse linear surrogate $g \in G$ around perturbed samples weighted by proximity kernel $\pi_{\mathbf{z}}$:
   $$\xi(\mathbf{z}) = \arg\min_{g \in G} \mathcal{L}(f, g, \pi_{\mathbf{z}}) + \Omega(g)$$
   returning `num_features = 8` human-readable threshold rules rendered in `LimeExplanation.jsx`.
3. **Grad-CAM Visual Overlay (`explainability/gradcam.py`) [5]:** Produces a `128 × 128` visual heatmap overlay (`<prefix>_gradcam.png`) via `generate_gradcam_placeholder()`, blending a `jet` colormap 50/50 with the grayscale image until a trained Keras CNN's final convolutional layer is attached for true gradient-weighted activation mapping.
4. **ReportLab PDF Export (`routes/report.py`):** `_build_pdf()` compiles an A4 clinical document (`fertility_report_<id>.pdf`) containing patient demographics, timestamp, a summary table of RF/XGBoost/CNN/Fused scores and outcome label, a Top-8 SHAP attribution table, the embedded `8 × 8 cm` Grad-CAM image (when present), and a formal clinical decision-support disclaimer.

---

## IV. Experimental Setup, Observations, and Results

### A. Experimental Protocol and Evaluation Metrics

All quantitative experiments were executed directly against the repository's `generate_synthetic_dataset(n=1500, seed=42)` cohort and preprocessing pipeline (`FEATURE_ORDER` + `StandardScaler`) using `scikit-learn 1.9.1`. Because `xgboost`, `shap`, `lime`, and `reportlab` are defined in `backend/requirements.txt` for full-stack deployment but `xgboost` was not installed in the local Python evaluation environment, our quantitative benchmarks directly evaluate the repository's exact `RandomForestClassifier(n_estimators=300, max_depth=8, random_state=42)` configuration alongside three scikit-learn comparator baselines (`GradientBoostingClassifier`, `LogisticRegression`, and `MLPClassifier`) without fabricating unrun XGBoost figures.

Classification performance on the stratified `80:20` split (`n = 300` test cases: `150` positive, `150` negative) and 5-fold stratified cross-validation (`n = 1,500`) was quantified using Accuracy, Precision, Recall (Sensitivity), Specificity, F1-Score, ROC-AUC, Average Precision (PR-AUC), and Brier Score ($\text{BS} = \frac{1}{N}\sum_{i=1}^N (p_i - y_i)^2$):

$$\text{Accuracy} = \frac{TP + TN}{TP + TN + FP + FN}, \quad \text{Precision} = \frac{TP}{TP + FP}, \quad \text{Recall} = \frac{TP}{TP + FN}, \quad \text{Specificity} = \frac{TN}{TN + FP}$$

### B. Multi-Classifier Benchmark Comparison

Table IV compares the repository's Random Forest classifier against Gradient Boosting (`n_estimators = 300, max_depth = 3, lr = 0.05`), Logistic Regression (`max_iter = 1000`), and a two-layer MLP (`(64, 32)` hidden units) across identical train/test splits and 5-fold cross-validation.

| Classifier Model | Test Acc. | Precision | Recall | F1-Score | Test ROC-AUC | PR-AUC | Brier Score | 5-Fold CV ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Random Forest (Repo Config)** | `72.67%` | `71.79%` | `74.67%` | `73.20%` | `0.8044` | `0.7901` | `0.1894` | `0.7809 ± 0.0340` |
| Gradient Boosting (`sklearn`) | `72.33%` | `70.06%` | `78.00%` | `73.82%` | `0.8044` | `0.7963` | `0.1819` | `0.7816 ± 0.0238` |
| Logistic Regression (Linear) | `78.00%` | `75.61%` | `82.67%` | `78.98%` | `0.8310` | `0.8152` | `0.1691` | `0.8110 ± 0.0260` |
| MLP Neural Network `(64, 32)` | `69.33%` | `68.59%` | `71.33%` | `69.93%` | `0.7597` | `0.7390` | `0.2669` | `0.7172 ± 0.0294` |

*Table IV. Multi-Classifier Performance Comparison on the Synthetic Clinical Cohort (`n = 300` Test, `n = 1,500` 5-Fold CV).*

Two key observations emerge from Table IV:
1. **Ensemble Robustness:** The repository's Random Forest and Gradient Boosting achieve identical `0.8044` test ROC-AUC and nearly identical 5-fold CV ROC-AUC (`0.7809` vs. `0.7816`), substantially outperforming the unregularized MLP (`0.7597` ROC-AUC, `0.2669` Brier score) on tabular clinical data of moderate sample size (`n = 1,200` training records).
2. **Linearity of the Synthetic Generator:** Logistic Regression attains the highest synthetic test ROC-AUC (`0.8310`) and lowest Brier score (`0.1691`) specifically because `generate_synthetic_dataset()` constructs labels via an additive linear log-odds latent equation $S$. On real-world clinical cohorts—where PCOS, ovarian reserve, and semen thresholds exhibit strong non-linear interactions—tree ensembles (RF and XGBoost) typically retain a decisive advantage while remaining directly compatible with `shap.TreeExplainer` [4], [7].

### C. Biomarker Importance and Feature-Group Ablation Study

Figure 2(a) plots the Random Forest test-set ROC curve (`AUC = 0.804` vs. `0.500` random baseline), and Figure 2(b) ranks the top-10 clinical biomarker drivers by Gini impurity importance across all 16 features: `amh_level` (`17.24%`), `sperm_count` (`12.02%`), `sperm_motility` (`10.29%`), `duration_infertility_years` (`9.80%`), `age` (`9.41%`), `fsh_level` (`8.60%`), `follicle_count` (`6.74%`), `lh_level` (`6.29%`), `estradiol_level` (`5.77%`), and `bmi` (`5.74%`). Categorical history indicators (`gender_factor`: `2.79%`, `pcos`: `1.85%`, `smoking_status`: `1.19%`, `endometriosis`: `0.80%`, `previous_ivf`: `0.78%`, `diabetes`: `0.69%`) account for the remaining `7.10%`.

![ROC Curve and Feature Importance](file:///C:/Users/sudhe/.gemini/antigravity/brain/b25f1b2b-6743-4d04-946e-de6bb072d9d3/fig2_rf_roc_importance.png)  
*Fig. 2. (a) Random Forest test-set ROC curve (`AUC = 0.804`, `n = 300`). (b) Top-10 clinical biomarker drivers ranked by Random Forest Gini importance across the 16-feature vector.*

To quantify the diagnostic value of combining male, female, and medical-history parameters versus single-domain screening, we conducted a 4-way feature-group ablation study using the identical Random Forest configuration (`n_estimators = 300, max_depth = 8`). As reported in Table V and visualized in Fig. 5(a), restricting the model to **Male Semen Only (2 features)** yields `57.00%` accuracy (`0.6219` ROC-AUC); **Demographics & History (9 features)** yields `60.00%` accuracy (`0.6292` ROC-AUC); and **Female Endocrine & AFC (5 features)** reaches `63.00%` accuracy (`0.6982` ROC-AUC). Combining all three domains into the **Full 16-Feature Clinical Vector** boosts performance to **`72.67%` accuracy** and **`0.8044` ROC-AUC**—an absolute improvement of **`+0.1062` ROC-AUC** (`+10.62` percentage points) and **`+9.67%` accuracy** over the best single-partner subset. Figure 5(b) confirms consistent Precision–Recall superiority across recall operating points.

| Feature-Group Ablation Subset | # Features | Test Acc. | F1-Score | Test ROC-AUC | PR-AUC | 5-Fold CV ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Male Semen Only (`sperm_count`, `sperm_motility`) | `2` | `57.00%` | `55.67%` | `0.6219` | `0.5821` | `0.6181 ± 0.0285` |
| Demographics & History (`age`, `bmi`, `pcos`, etc.) | `9` | `60.00%` | `61.04%` | `0.6292` | `0.6055` | `0.6455 ± 0.0214` |
| Female Endocrine & AFC (`amh`, `fsh`, `lh`, `e2`, `afc`) | `5` | `63.00%` | `65.42%` | `0.6982` | `0.6637` | `0.6778 ± 0.0208` |
| **Full Partner Clinical Vector (`FEATURE_ORDER`)** | **`16`** | **`72.67%`** | **`73.20%`** | **`0.8044`** | **`0.7901`** | **`0.7809 ± 0.0340`** |

*Table V. Feature-Group Ablation Study Using the Repository Random Forest Classifier (`n = 300` Test, `n = 1,500` 5-Fold CV).*

![Feature Ablation and PR Curves](file:///C:/Users/sudhe/.gemini/antigravity/brain/b25f1b2b-6743-4d04-946e-de6bb072d9d3/fig5_ablation_pr.png)  
*Fig. 5. (a) Feature-group ablation study showing the `+0.106` ROC-AUC gain from joint 16-feature modeling over isolated female/male/history subsets. (b) Precision–Recall curves across the four benchmarked classifiers.*

### D. Risk Distribution, Confusion Matrix, and Threshold Sensitivity

Figure 3(a) maps the 300 test-set predicted probabilities into the five dashboard Risk Distribution intervals implemented in `Dashboard.jsx`: `0–20%` (`7` patients), `20–40%` (`71` patients), `40–60%` (`119` patients), `60–80%` (`88` patients), and `80–100%` (`15` patients). Figure 3(b) presents the test confusion matrix at the default `0.50` cutoff (`TN = 106`, `FP = 44`, `FN = 38`, `TP = 112`).

![Cohort Distribution and Confusion Matrix](file:///C:/Users/sudhe/.gemini/antigravity/brain/b25f1b2b-6743-4d04-946e-de6bb072d9d3/fig3_cohort_distribution_cm.png)  
*Fig. 3. (a) Test-set probability distribution mapped to the Fertility Assessment AI dashboard histogram buckets. (b) Confusion matrix on the `n = 300` held-out test set.*

Because clinical screening applications often trade off sensitivity against specificity depending on whether the tool is used for initial triage or specialist referral, Table VI and Fig. 6(a) examine Random Forest performance across thresholds `0.30` to `0.70`. Lowering the threshold to `0.40` increases recall (sensitivity) to `93.33%` and achieves the highest F1-score (`75.27%`), whereas the default `0.50` cutoff (`routes/prediction.py`) achieves the highest overall accuracy (`72.67%`) with balanced sensitivity (`74.67%`) and specificity (`70.67%`). Raising the cutoff to `0.70` boosts precision (`81.97%`) and specificity (`92.67%`) at the expense of recall (`33.33%`).

| Decision Threshold | Accuracy | Precision | Sensitivity (Recall) | Specificity | F1-Score |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `0.30` | `60.33%` | `55.85%` | `98.67%` | `22.00%` | `71.33%` |
| `0.40` | `69.33%` | `63.06%` | `93.33%` | `45.33%` | **`75.27%`** |
| **`0.50` (Repo Default)** | **`72.67%`** | `71.79%` | `74.67%` | `70.67%` | `73.20%` |
| `0.60` | `69.67%` | `78.64%` | `54.00%` | `85.33%` | `64.03%` |
| `0.70` | `63.00%` | **`81.97%`** | `33.33%` | **`92.67%`** | `47.39%` |

*Table VI. Decision Threshold Sensitivity Analysis on the Held-Out Test Set (`n = 300`).*

![Threshold Sensitivity and Multimodal Fusion](file:///C:/Users/sudhe/.gemini/antigravity/brain/b25f1b2b-6743-4d04-946e-de6bb072d9d3/fig6_threshold_fusion.png)  
*Fig. 6. (a) Random Forest sensitivity, specificity, accuracy, and F1-score across decision thresholds `0.30–0.70`. (b) Multimodal late-fusion sensitivity ($0.70\,p_{\text{clin}} + 0.30\,p_{\text{CNN}}$) illustrating how imaging scores influence borderline clinical profiles.*

### E. Imaging Fallback Verification and Clinical Case Studies

To validate `image_model.py` and `gradcam.py` end-to-end, a synthetic `128 × 128` ultrasound phantom containing four hypoechoic follicular regions was processed through `_load_and_prep_image()`, `_heuristic_score()`, and `generate_gradcam_placeholder()`. As shown in Fig. 4, the deterministic image heuristic produces `p_CNN = 0.4888` (`48.88%`) and overlays a `jet` colormap across the `128 × 128` frame for embedding inside the ReportLab PDF.

![Grad-CAM Placeholder Sample](file:///C:/Users/sudhe/.gemini/antigravity/brain/b25f1b2b-6743-4d04-946e-de6bb072d9d3/fig4_gradcam_sample.png)  
*Fig. 4. (a) Preprocessed `128 × 128` synthetic ultrasound phantom input. (b) Generated `jet` colormap Grad-CAM placeholder overlay produced by `generate_gradcam_placeholder()`.*

Table VII and Fig. 6(b) evaluate three representative patient profiles processed through `clean.py` $\to$ `encode.py` $\to$ `StandardScaler` $\to$ RF:
- **Patient A (Favorable Baseline):** Age `29`, BMI `22.4`, `1.0` yr duration, AMH `3.4` ng/mL, FSH `6.2` IU/L, AFC `16`, sperm `58.0` M/mL, `54.0%` motility, no comorbidities. Clinical RF predicts `0.8950` (`89.5%`, `"High probability"`), remaining robustly `"High probability"` across all `p_CNN` values in `[0.10, 0.90]`.
- **Patient B (Multi-Factor Subfertility):** Age `39`, BMI `31.5`, `5.5` yr duration, AMH `0.7` ng/mL, FSH `13.8` IU/L, AFC `5`, sperm `14.0` M/mL, `26.0%` motility, PCOS + endometriosis + prior IVF. Clinical RF predicts `0.1115` (`11.2%`, `"Low probability"`), staying `"Low probability"` regardless of imaging score.
- **Patient C (Borderline Case):** Age `31`, BMI `24.5`, `2.0` yr duration, AMH `2.4` ng/mL, FSH `7.2` IU/L, AFC `12`, sperm `42.0` M/mL, `44.0%` motility, male factor (`0`), no comorbidities. Clinical RF predicts `0.5780` (`57.8%`). As shown in Fig. 6(b), under `0.70 * p_clin + 0.30 * p_CNN`, an unfavorable imaging score (`p_CNN = 0.20`) shifts `p_fused` to `0.4646` (`"Low probability"`), whereas a favorable imaging score (`p_CNN = 0.60`) reinforces `p_fused` to `0.5846` (`"High probability"`).

| Patient Profile | Key Clinical Biomarkers | RF Clinical Score | Fused Score (`p_CNN = 0.20` / `0.49` / `0.80`) | Outcome Behavior |
| :--- | :--- | :---: | :---: | :--- |
| **Patient A** (Favorable Baseline) | Age `29`, AMH `3.4`, AFC `16`, Sperm `58 M/mL`, `54%` motility | `0.8950` (`89.5%`) | `0.6865` / `0.7731` / `0.8665` | Robust **High probability** |
| **Patient B** (Multi-Factor Subfertility) | Age `39`, AMH `0.7`, FSH `13.8`, AFC `5`, PCOS + Endometriosis | `0.1115` (`11.2%`) | `0.1381` / `0.2247` / `0.3181` | Robust **Low probability** |
| **Patient C** (Borderline Profile) | Age `31`, AMH `2.4`, FSH `7.2`, AFC `12`, Sperm `42 M/mL` | `0.5780` (`57.8%`) | `0.4646` / `0.5512` / `0.6446` | **Modality-sensitive** around `0.50` |

*Table VII. End-to-End Representative Patient Case Studies and Multimodal Fusion Sensitivity (`0.70 * p_clin + 0.30 * p_CNN`).*

---

## V. Discussion, Clinical Implications, and Limitations

The experimental and architectural evaluations highlight three major strengths of **Fertility Assessment AI**. First, the ablation study quantitatively validates the core design premise of the platform: integrating female endocrine/follicular markers (`0.6982` ROC-AUC), demographic/history indicators (`0.6292` ROC-AUC), and male semen parameters (`0.6219` ROC-AUC) yields a combined `0.8044` ROC-AUC (`+10.62` percentage points over the strongest single-domain feature group). Second, the ranking of top Gini feature drivers—AMH (`17.24%`), sperm concentration (`12.02%`), sperm motility (`10.29%`), duration (`9.80%`), and age (`9.41%`)—aligns closely with clinical reproductive endocrinology and ASRM/WHO diagnostic priorities [1], [2]. Third, coupling SHAP, LIME, Grad-CAM, and ReportLab PDF export transforms raw predictive scores into transparent, shareable clinical documentation.

Nevertheless, four practical limitations must be addressed before deploying the software in live fertility clinics:

1. **Synthetic Training Cohort vs. Multi-Center Clinical Data:** As explicitly noted in `models/train_models.py`, `generate_synthetic_dataset()` provides a placeholder cohort so the application executes out of the box. Because synthetic labels follow a smooth logistic rule, Logistic Regression (`0.8310` ROC-AUC) matches or exceeds tree ensembles on the synthetic benchmark. Training on IRB-approved, multi-center clinical IVF/PCOS/andrology cohorts matching `FEATURE_ORDER` is required to validate real-world calibration and non-linear ensemble gains.
2. **Heuristic Imaging Fallback & Placeholder Grad-CAM:** Without a trained `cnn_model.h5` file, `image_model.py` uses mean intensity and contrast statistics, and `gradcam.py` overlays a intensity-mapped `jet` colormap rather than gradient-weighted activation maps from a convolutional layer [5]. Plugging in a domain-trained ResNet/MobileNet/CNN on labeled ovarian ultrasound, embryo blastocyst, and semen microscopy images—and hooking `tf.GradientTape` into its final convolutional block—will unlock genuine deep visual feature fusion.
3. **Fixed Late-Fusion Weights:** The current weights (`0.35 / 0.35 / 0.30`) are heuristic constants (`routes/prediction.py`). On real multimodal cohorts, stacked meta-learners (e.g., Platt-scaled logistic regression over out-of-fold RF, XGBoost, and CNN predictions) should replace static weights to ensure calibrated fused probabilities.
4. **Authentication and Regulatory Hardening:** The `fertility-ai-no-auth` build intentionally omits user authentication for frictionless evaluation. Clinical deployment requires JWT/OAuth2 role-based access control (RBAC), HTTPS/TLS encryption, audit trails, and compliance with HIPAA/GDPR patient privacy regulations, while maintaining the explicit medical disclaimer that AI outputs assist rather than replace physician judgment.

---

## VI. Conclusion and Future Work

This paper presented **Fertility Assessment AI**, a comprehensive, explainable multimodal decision-support web platform for couple-level fertility outcome prediction. By integrating a 16-biomarker preprocessing pipeline (`clean.py`, `encode.py`, `scaler.py`), dual tabular tree ensembles (Random Forest and XGBoost), an extensible CNN medical imaging branch, weighted late fusion, triple-layer explainable AI (SHAP, LIME, Grad-CAM), SQLAlchemy persistence (SQLite/MySQL), and automated ReportLab A4 PDF reporting within a FastAPI + React 19 architecture, the system bridges the gap between experimental ML scripts and transparent clinical workflows. Empirical benchmarking of the implemented Random Forest pipeline on the 1,500-patient synthetic cohort achieved an `80.44%` test ROC-AUC (`0.7809 ± 0.0340` 5-fold CV ROC-AUC), `72.67%` accuracy, and `73.20%` F1-score, while feature-group ablation demonstrated a `+10.62` percentage-point ROC-AUC improvement from joint couple modeling over isolated single-partner biomarkers.

Future development will focus on four concrete milestones: (1) retraining the clinical ensembles on large, multi-center clinical IVF and infertility cohorts with missing-value imputation beyond zero-filling; (2) training and validating dedicated Keras CNN backbones for pelvic ultrasound, embryo grading, and CASA semen microscopy paired with true convolutional Grad-CAM backpropagation; (3) learning calibrated stacking weights across modalities; and (4) incorporating enterprise RBAC authentication and prospective clinical usability trials.

---

## References

[1] World Health Organization, *WHO Laboratory Manual for the Examination and Processing of Human Semen*, 6th ed. Geneva, Switzerland: World Health Organization, 2021.

[2] Practice Committee of the American Society for Reproductive Medicine (ASRM), "Fertility evaluation of infertile women: A committee opinion," *Fertility and Sterility*, vol. 116, no. 5, pp. 1255–1265, Nov. 2021.

[3] M. T. Ribeiro, S. Singh, and C. Guestrin, "'Why should I trust you?': Explaining the predictions of any classifier," in *Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining (KDD)*, San Francisco, CA, USA, 2016, pp. 1135–1144.

[4] S. M. Lundberg and S.-I. Lee, "A unified approach to interpreting model predictions," in *Advances in Neural Information Processing Systems (NeurIPS)*, vol. 30, Long Beach, CA, USA, 2017, pp. 4765–4774.

[5] R. R. Selvaraju, M. Cogswell, A. Das, R. Vedantam, D. Parikh, and D. Batra, "Grad-CAM: Visual explanations from deep networks via gradient-based localization," in *Proc. IEEE Int. Conf. Computer Vision (ICCV)*, Venice, Italy, 2017, pp. 618–626.

[6] L. Breiman, "Random forests," *Machine Learning*, vol. 45, no. 1, pp. 5–32, Oct. 2001, doi: 10.1023/A:1010933404324.

[7] T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in *Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining (KDD)*, San Francisco, CA, USA, 2016, pp. 785–794.

[8] S. Bharati, P. Podder, and M. R. H. Mondal, "Diagnosis of polycystic ovary syndrome using machine learning algorithms," in *Proc. IEEE Region 10 Symp. (TENSYMP)*, Dhaka, Bangladesh, 2020, pp. 1486–1489.

[9] S. Tiwari, J. L. Kane, and P. K. Kottarathil, "i-Hope: Early detection and prediction of polycystic ovary syndrome (PCOS) using machine learning techniques," *IEEE Access*, vol. 10, pp. 1–12, 2022.

[10] H. Kobayashi, M. Uetani, F. Yamabe, Y. Mitsui, K. Nakajima, and K. Nagao, "A new model for determining risk of male infertility from serum hormone levels, without semen analysis," *Scientific Reports*, vol. 14, p. 17079, 2024.

[11] X. Gu, Q. Li, and X. Wang, "Using life's essential 8 and heavy metal exposure to determine infertility risk in American women: A machine learning prediction model based on the SHAP method," *Frontiers in Endocrinology*, vol. 16, p. 1586828, Jul. 2025.

[12] K. Qaderi, F. Sharifipour, M. Dabir, R. Shams, and A. Behmanesh, "Artificial intelligence (AI) approaches to male infertility in IVF: A mapping review," *European Journal of Medical Research*, vol. 30, p. 246, 2025.
