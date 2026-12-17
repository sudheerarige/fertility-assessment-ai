"""
Model Training Script for Fertility Assessment AI.

Generates explicitly labeled SYNTHETIC clinical cohorts (n=1500, seed=42) for:
  1. Couple-Level Model (16-feature vector from the IEEE paper)
  2. Female Fertility Model (14 features including menstrual cycle regularity)
  3. Male Fertility Model (11 features aligned to WHO 6th Edition parameters)

Trains:
  - RandomForestClassifier (primary bagging ensemble, 300 trees, max_depth=8)
  - XGBClassifier (if xgboost installed) OR GradientBoostingClassifier (explicitly labeled fallback)

Saves scalers, models, training medians (for missing-data imputation), SHAP backgrounds,
and a verified model_manifest.json reporting exact observed test/CV metrics.
"""
import datetime
import json
import os
import sys
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, average_precision_score, brier_score_loss,
    f1_score, precision_score, recall_score, roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.preprocessing import StandardScaler

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from preprocessing.encode import (
    COUPLE_FEATURE_ORDER, FEMALE_FEATURE_ORDER, MALE_FEATURE_ORDER,
)

try:
    from xgboost import XGBClassifier
    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False

RANDOM_STATE = 42


def generate_synthetic_couple_dataset(n: int = 1500, seed: int = RANDOM_STATE):
    """Synthetic 16-feature couple cohort matching the IEEE paper's generative model."""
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

    df = pd.DataFrame({
        "age": age, "bmi": bmi, "duration_infertility_years": duration,
        "amh_level": amh, "fsh_level": fsh, "lh_level": lh,
        "estradiol_level": estradiol, "follicle_count": follicle_count,
        "sperm_count": sperm_count, "sperm_motility": sperm_motility,
        "gender_factor": gender_factor, "smoking_status": smoking,
        "pcos": pcos, "endometriosis": endometriosis,
        "diabetes": diabetes, "previous_ivf": previous_ivf,
    })[COUPLE_FEATURE_ORDER]

    score = (
        -0.05 * (age - 30)
        - 0.03 * (bmi - 24).clip(0, None)
        - 0.15 * duration
        + 0.35 * amh
        - 0.08 * fsh
        + 0.02 * follicle_count
        + 0.015 * sperm_count
        + 0.02 * sperm_motility
        - 0.6 * pcos
        - 0.5 * endometriosis
        - 0.4 * diabetes
        - 0.3 * previous_ivf
        - 0.4 * (gender_factor > 0)
        + rng.normal(0, 1.0, n)
    )
    prob = 1 / (1 + np.exp(-(score - np.median(score))))
    label = (prob > 0.5).astype(int)
    return df, label


def generate_synthetic_female_dataset(n: int = 1500, seed: int = RANDOM_STATE + 1):
    """Synthetic 14-feature female endocrine & ovarian reserve cohort."""
    rng = np.random.default_rng(seed)
    age = rng.normal(32, 5, n).clip(18, 48)
    bmi = rng.normal(25, 4.2, n).clip(16, 45)
    duration = rng.exponential(2.4, n).clip(0, 15)
    pcos = rng.binomial(1, 0.23, n)
    cycle_regularity = np.where(pcos == 1, rng.choice([0, 1, 2], n, p=[0.2, 0.65, 0.15]), rng.choice([0, 1, 2], n, p=[0.8, 0.17, 0.03]))
    amh = rng.normal(2.6, 1.5, n).clip(0.05, 12)
    fsh = rng.normal(7.0, 3.0, n).clip(1, 28)
    lh = rng.normal(6.2, 2.8, n).clip(0.5, 24)
    estradiol = rng.normal(50, 25, n).clip(5, 300)
    follicle_count = rng.normal(12, 6, n).clip(0, 35)
    endometriosis = rng.binomial(1, 0.15, n)
    diabetes = rng.binomial(1, 0.10, n)
    previous_ivf = rng.binomial(1, 0.22, n)
    smoking = rng.integers(0, 3, n)

    df = pd.DataFrame({
        "age": age, "bmi": bmi, "duration_infertility_years": duration,
        "cycle_regularity": cycle_regularity,
        "amh_level": amh, "fsh_level": fsh, "lh_level": lh,
        "estradiol_level": estradiol, "follicle_count": follicle_count,
        "pcos": pcos, "endometriosis": endometriosis, "diabetes": diabetes,
        "previous_ivf": previous_ivf, "smoking_status": smoking,
    })[FEMALE_FEATURE_ORDER]

    score = (
        -0.06 * (age - 30)
        - 0.035 * (bmi - 24).clip(0, None)
        - 0.14 * duration
        - 0.45 * cycle_regularity
        + 0.38 * amh
        - 0.09 * fsh
        + 0.03 * follicle_count
        - 0.55 * pcos
        - 0.50 * endometriosis
        - 0.35 * diabetes
        - 0.25 * previous_ivf
        - 0.20 * smoking
        + rng.normal(0, 0.95, n)
    )
    prob = 1 / (1 + np.exp(-(score - np.median(score))))
    label = (prob > 0.5).astype(int)
    return df, label


def generate_synthetic_male_dataset(n: int = 1500, seed: int = RANDOM_STATE + 2):
    """Synthetic 11-feature male semen & lifestyle cohort aligned with WHO 6th Ed. parameters."""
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

    df = pd.DataFrame({
        "male_age": male_age, "male_bmi": male_bmi, "duration_infertility_years": duration,
        "sperm_count": sperm_count, "progressive_motility": progressive_motility,
        "total_motility": total_motility, "sperm_morphology": sperm_morphology,
        "semen_volume": semen_volume, "male_diabetes": male_diabetes,
        "male_smoking_status": male_smoking_status,
        "previous_reproductive_issues": previous_reproductive_issues,
    })[MALE_FEATURE_ORDER]

    score = (
        -0.03 * (male_age - 32)
        - 0.025 * (male_bmi - 25).clip(0, None)
        - 0.12 * duration
        + 0.024 * sperm_count
        + 0.032 * progressive_motility
        + 0.015 * total_motility
        + 0.14 * sperm_morphology
        + 0.25 * semen_volume
        - 0.40 * male_diabetes
        - 0.25 * male_smoking_status
        - 0.55 * previous_reproductive_issues
        + rng.normal(0, 0.90, n)
    )
    prob = 1 / (1 + np.exp(-(score - np.median(score))))
    label = (prob > 0.5).astype(int)
    return df, label


def _train_scope(scope: str, df: pd.DataFrame, y: np.ndarray) -> dict:
    X_train, X_test, y_train, y_test = train_test_split(
        df, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )
    medians = {col: round(float(X_train[col].median()), 4) for col in df.columns}

    scaler = StandardScaler()
    X_tr_s = scaler.fit_transform(X_train.values)
    X_te_s = scaler.transform(X_test.values)
    X_all_s = StandardScaler().fit_transform(df.values)

    rf = RandomForestClassifier(
        n_estimators=300, max_depth=8, random_state=RANDOM_STATE, n_jobs=-1
    )
    rf.fit(X_tr_s, y_train)

    if HAS_XGBOOST:
        sec_model = XGBClassifier(
            n_estimators=300, max_depth=5, learning_rate=0.05,
            random_state=RANDOM_STATE, eval_metric="logloss",
        )
        sec_name = "XGBoost"
    else:
        sec_model = GradientBoostingClassifier(
            n_estimators=300, max_depth=3, learning_rate=0.05, random_state=RANDOM_STATE
        )
        sec_name = "GradientBoostingClassifier (XGBoost fallback)"

    sec_model.fit(X_tr_s, y_train)

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

    def _metrics(clf, name):
        yp = clf.predict(X_te_s)
        yprob = clf.predict_proba(X_te_s)[:, 1]
        cv_auc = cross_val_score(clf, X_all_s, y, cv=cv, scoring="roc_auc")
        return {
            "model_name": name,
            "test_n": int(len(y_test)),
            "train_n": int(len(y_train)),
            "accuracy": round(float(accuracy_score(y_test, yp)), 4),
            "precision": round(float(precision_score(y_test, yp)), 4),
            "recall": round(float(recall_score(y_test, yp)), 4),
            "f1_score": round(float(f1_score(y_test, yp)), 4),
            "roc_auc": round(float(roc_auc_score(y_test, yprob)), 4),
            "pr_auc": round(float(average_precision_score(y_test, yprob)), 4),
            "brier_score": round(float(brier_score_loss(y_test, yprob)), 4),
            "cv5_roc_auc_mean": round(float(cv_auc.mean()), 4),
            "cv5_roc_auc_std": round(float(cv_auc.std()), 4),
        }

    rf_metrics = _metrics(rf, "Random Forest")
    sec_metrics = _metrics(sec_model, sec_name)

    joblib.dump(scaler, os.path.join(config.MODEL_DIR, f"scaler_{scope}.pkl"))
    joblib.dump(rf, os.path.join(config.MODEL_DIR, f"rf_{scope}.pkl"))
    joblib.dump(sec_model, os.path.join(config.MODEL_DIR, f"sec_{scope}.pkl"))
    joblib.dump(X_tr_s[:100], os.path.join(config.MODEL_DIR, f"bg_{scope}.pkl"))
    with open(os.path.join(config.MODEL_DIR, f"medians_{scope}.json"), "w", encoding="utf-8") as f:
        json.dump(medians, f, indent=2)

    return {
        "scope": scope,
        "features": list(df.columns),
        "n_features": int(df.shape[1]),
        "n_total": int(len(df)),
        "random_forest": rf_metrics,
        "secondary_model": sec_metrics,
    }


def main():
    print("Training Fertility Assessment AI prototype models on synthetic clinical cohorts...")
    couple_df, couple_y = generate_synthetic_couple_dataset()
    female_df, female_y = generate_synthetic_female_dataset()
    male_df, male_y = generate_synthetic_male_dataset()

    manifest = {
        "generated_at": datetime.datetime.utcnow().replace(microsecond=0).isoformat() + "Z",
        "is_prototype": True,
        "xgboost_installed": HAS_XGBOOST,
        "training_data_notice": (
            "SYNTHETIC PROTOTYPE COHORT (n=1500 per scope, seed=42). "
            "Not clinically validated; replace with IRB-approved clinical records before medical use."
        ),
        "scopes": {
            "couple": _train_scope("couple", couple_df, couple_y),
            "female": _train_scope("female", female_df, female_y),
            "male": _train_scope("male", male_df, male_y),
        },
    }
    manifest_path = os.path.join(config.MODEL_DIR, "model_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"Saved model artifacts & manifest to {config.MODEL_DIR}")
    print(json.dumps(manifest["scopes"], indent=2))


if __name__ == "__main__":
    main()
