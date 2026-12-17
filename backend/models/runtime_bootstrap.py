"""Pure-NumPy/Scikit-learn runtime artifact bootstrap for read-only/serverless environments."""
import json
import os
import sys
import joblib
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from preprocessing.encode import (
    COUPLE_FEATURE_ORDER, FEMALE_FEATURE_ORDER, MALE_FEATURE_ORDER,
)

RANDOM_STATE = 42


def _couple_data(n: int = 1500, seed: int = RANDOM_STATE):
    rng = np.random.default_rng(seed)
    age = rng.normal(32, 5, n).clip(18, 48)
    bmi = rng.normal(25, 4, n).clip(16, 45)
    duration = rng.exponential(2.5, n).clip(0, 15)
    amh = rng.normal(2.5, 1.5, n).clip(0.05, 10)
    fsh = rng.normal(7, 3, n).clip(1, 25)
    lh = rng.normal(6, 2.5, n).clip(0.5, 20)
    estradiol = rng.normal(50, 25, n).clip(5, 300)
    follicle_count = rng.normal(12, 6, n).clip(0, 35)
    sperm_count = rng.normal(45, 25, n).clip(0, 150)
    sperm_motility = rng.normal(45, 15, n).clip(0, 100)
    gender_factor = rng.integers(0, 4, n)
    smoking = rng.integers(0, 3, n)
    pcos = rng.binomial(1, 0.22, n)
    endometriosis = rng.binomial(1, 0.15, n)
    diabetes = rng.binomial(1, 0.10, n)
    previous_ivf = rng.binomial(1, 0.25, n)
    cols = {
        "age": age, "bmi": bmi, "duration_infertility_years": duration,
        "amh_level": amh, "fsh_level": fsh, "lh_level": lh,
        "estradiol_level": estradiol, "follicle_count": follicle_count,
        "sperm_count": sperm_count, "sperm_motility": sperm_motility,
        "gender_factor": gender_factor, "smoking_status": smoking,
        "pcos": pcos, "endometriosis": endometriosis,
        "diabetes": diabetes, "previous_ivf": previous_ivf,
    }
    X = np.column_stack([cols[k] for k in COUPLE_FEATURE_ORDER])
    score = (
        -0.05 * (age - 30) - 0.03 * (bmi - 24).clip(0, None) - 0.15 * duration
        + 0.35 * amh - 0.08 * fsh + 0.02 * follicle_count
        + 0.015 * sperm_count + 0.02 * sperm_motility - 0.6 * pcos
        - 0.5 * endometriosis - 0.4 * diabetes - 0.3 * previous_ivf
        - 0.4 * (gender_factor > 0) + rng.normal(0, 1.0, n)
    )
    prob = 1 / (1 + np.exp(-(score - np.median(score))))
    return COUPLE_FEATURE_ORDER, X, (prob > 0.5).astype(int)


def _female_data(n: int = 1500, seed: int = RANDOM_STATE + 1):
    rng = np.random.default_rng(seed)
    age = rng.normal(32, 5, n).clip(18, 48)
    bmi = rng.normal(25, 4.2, n).clip(16, 45)
    duration = rng.exponential(2.4, n).clip(0, 15)
    pcos = rng.binomial(1, 0.23, n)
    cycle_regularity = np.where(
        pcos == 1, rng.choice([0, 1, 2], n, p=[0.2, 0.65, 0.15]), rng.choice([0, 1, 2], n, p=[0.8, 0.17, 0.03])
    )
    amh = rng.normal(2.6, 1.5, n).clip(0.05, 12)
    fsh = rng.normal(7.0, 3.0, n).clip(1, 28)
    lh = rng.normal(6.2, 2.8, n).clip(0.5, 24)
    estradiol = rng.normal(50, 25, n).clip(5, 300)
    follicle_count = rng.normal(12, 6, n).clip(0, 35)
    endometriosis = rng.binomial(1, 0.15, n)
    diabetes = rng.binomial(1, 0.10, n)
    previous_ivf = rng.binomial(1, 0.22, n)
    smoking = rng.integers(0, 3, n)
    cols = {
        "age": age, "bmi": bmi, "duration_infertility_years": duration,
        "cycle_regularity": cycle_regularity, "amh_level": amh, "fsh_level": fsh,
        "lh_level": lh, "estradiol_level": estradiol, "follicle_count": follicle_count,
        "pcos": pcos, "endometriosis": endometriosis, "diabetes": diabetes,
        "previous_ivf": previous_ivf, "smoking_status": smoking,
    }
    X = np.column_stack([cols[k] for k in FEMALE_FEATURE_ORDER])
    score = (
        -0.06 * (age - 30) - 0.035 * (bmi - 24).clip(0, None) - 0.14 * duration
        - 0.45 * cycle_regularity + 0.38 * amh - 0.09 * fsh + 0.03 * follicle_count
        - 0.55 * pcos - 0.50 * endometriosis - 0.35 * diabetes
        - 0.25 * previous_ivf - 0.20 * smoking + rng.normal(0, 0.95, n)
    )
    prob = 1 / (1 + np.exp(-(score - np.median(score))))
    return FEMALE_FEATURE_ORDER, X, (prob > 0.5).astype(int)


def _male_data(n: int = 1500, seed: int = RANDOM_STATE + 2):
    rng = np.random.default_rng(seed)
    male_age = rng.normal(34, 5.5, n).clip(18, 60)
    male_bmi = rng.normal(26, 4.0, n).clip(16, 45)
    duration = rng.exponential(2.4, n).clip(0, 15)
    sperm_count = rng.normal(45, 24, n).clip(0, 150)
    progressive_motility = rng.normal(36, 13, n).clip(0, 85)
    total_motility = (progressive_motility + rng.normal(14, 5, n).clip(2, 30)).clip(0, 100)
    sperm_morphology = rng.normal(6.0, 3.0, n).clip(0, 25)
    semen_volume = rng.normal(2.6, 1.0, n).clip(0.3, 8.0)
    male_diabetes = rng.binomial(1, 0.10, n)
    male_smoking_status = rng.integers(0, 3, n)
    previous_reproductive_issues = rng.binomial(1, 0.16, n)
    cols = {
        "male_age": male_age, "male_bmi": male_bmi, "duration_infertility_years": duration,
        "sperm_count": sperm_count, "progressive_motility": progressive_motility,
        "total_motility": total_motility, "sperm_morphology": sperm_morphology,
        "semen_volume": semen_volume, "male_diabetes": male_diabetes,
        "male_smoking_status": male_smoking_status,
        "previous_reproductive_issues": previous_reproductive_issues,
    }
    X = np.column_stack([cols[k] for k in MALE_FEATURE_ORDER])
    score = (
        -0.03 * (male_age - 32) - 0.025 * (male_bmi - 25).clip(0, None)
        - 0.12 * duration + 0.024 * sperm_count + 0.032 * progressive_motility
        + 0.015 * total_motility + 0.14 * sperm_morphology + 0.25 * semen_volume
        - 0.40 * male_diabetes - 0.25 * male_smoking_status
        - 0.55 * previous_reproductive_issues + rng.normal(0, 0.90, n)
    )
    prob = 1 / (1 + np.exp(-(score - np.median(score))))
    return MALE_FEATURE_ORDER, X, (prob > 0.5).astype(int)


def ensure_scope_models(scope: str) -> dict:
    """Train and cache lightweight sklearn models to RUNTIME_MODEL_DIR if absent."""
    os.makedirs(config.RUNTIME_MODEL_DIR, exist_ok=True)
    rf_path = os.path.join(config.RUNTIME_MODEL_DIR, f"rf_{scope}.pkl")
    sec_path = os.path.join(config.RUNTIME_MODEL_DIR, f"sec_{scope}.pkl")
    scaler_path = os.path.join(config.RUNTIME_MODEL_DIR, f"scaler_{scope}.pkl")
    bg_path = os.path.join(config.RUNTIME_MODEL_DIR, f"bg_{scope}.pkl")
    med_path = os.path.join(config.RUNTIME_MODEL_DIR, f"medians_{scope}.json")

    if os.path.exists(rf_path) and os.path.exists(sec_path):
        with open(med_path, "r", encoding="utf-8") as f:
            medians = json.load(f)
        return {
            "rf": joblib.load(rf_path),
            "sec": joblib.load(sec_path),
            "medians": medians,
            "secondary_model_name": "GradientBoostingClassifier (XGBoost fallback)",
        }

    builders = {"couple": _couple_data, "female": _female_data, "male": _male_data}
    cols, X, y = builders[scope]()
    X_train, _, y_train, _ = train_test_split(X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y)
    medians = {col: round(float(np.median(X_train[:, i])), 4) for i, col in enumerate(cols)}

    scaler = StandardScaler()
    X_tr_s = scaler.fit_transform(X_train)

    rf = RandomForestClassifier(n_estimators=300, max_depth=8, random_state=RANDOM_STATE, n_jobs=1)
    rf.fit(X_tr_s, y_train)

    sec = GradientBoostingClassifier(n_estimators=300, max_depth=3, learning_rate=0.05, random_state=RANDOM_STATE)
    sec.fit(X_tr_s, y_train)

    joblib.dump(rf, rf_path, compress=("xz", 3))
    joblib.dump(sec, sec_path, compress=("xz", 3))
    if not os.path.exists(scaler_path):
        joblib.dump(scaler, scaler_path)
    if not os.path.exists(bg_path):
        joblib.dump(X_tr_s[:100], bg_path)
    with open(med_path, "w", encoding="utf-8") as f:
        json.dump(medians, f, indent=2)

    return {
        "rf": rf,
        "sec": sec,
        "medians": medians,
        "secondary_model_name": "GradientBoostingClassifier (XGBoost fallback)",
    }
