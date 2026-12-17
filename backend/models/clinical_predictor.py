"""
Clinical Prediction Wrapper for Female, Male, and Couple-Level Models.
Loads trained artifacts from models/artifacts/ and computes ensemble probabilities,
bootstrap/tree-variance uncertainty intervals, and global Gini feature importance.
"""
import json
import os
import sys
import joblib
import numpy as np

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from preprocessing.encode import (
    COUPLE_FEATURE_ORDER, FEMALE_FEATURE_ORDER, MALE_FEATURE_ORDER,
    encode_categorical, to_feature_vector,
)
from preprocessing.clean import clean_and_validate_payload
from preprocessing.scaler import scale_features

SCOPE_FEATURES = {
    "couple": COUPLE_FEATURE_ORDER,
    "female": FEMALE_FEATURE_ORDER,
    "male": MALE_FEATURE_ORDER,
}

_cache = {}


def get_model_manifest() -> dict:
    path = os.path.join(config.MODEL_DIR, "model_manifest.json")
    if not os.path.exists(path):
        return {
            "is_prototype": True,
            "models_trained": False,
            "training_data_notice": "Model artifacts not found. Run `python models/train_models.py`.",
        }
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    data["models_trained"] = True
    return data


def _load_scope_artifacts(scope: str):
    if scope not in SCOPE_FEATURES:
        raise ValueError(f"Unsupported assessment scope: {scope}")
    if scope not in _cache:
        rf_path = os.path.join(config.MODEL_DIR, f"rf_{scope}.pkl")
        sec_path = os.path.join(config.MODEL_DIR, f"sec_{scope}.pkl")
        med_path = os.path.join(config.MODEL_DIR, f"medians_{scope}.json")
        if not (os.path.exists(rf_path) and os.path.exists(sec_path)):
            from models.runtime_bootstrap import ensure_scope_models
            _cache[scope] = ensure_scope_models(scope)
            return _cache[scope]
        with open(med_path, "r", encoding="utf-8") as f:
            medians = json.load(f)
        manifest = get_model_manifest()
        sec_name = (
            manifest.get("scopes", {})
            .get(scope, {})
            .get("secondary_model", {})
            .get("model_name", "Secondary Tree Ensemble")
        )
        _cache[scope] = {
            "rf": joblib.load(rf_path),
            "sec": joblib.load(sec_path),
            "medians": medians,
            "secondary_model_name": sec_name,
        }
    return _cache[scope]


def predict_clinical_scope(scope: str, raw_payload: dict) -> dict:
    """
    Validates, imputes missing values with cohort medians, encodes, scales,
    and runs RF + Secondary (XGBoost or GBDT fallback) prediction.
    """
    artifacts = _load_scope_artifacts(scope)
    expected_fields = SCOPE_FEATURES[scope]
    cleaned, errors, imputed_fields = clean_and_validate_payload(
        raw_payload, expected_fields, artifacts["medians"]
    )
    if errors:
        raise ValueError(" | ".join(errors))

    encoded = encode_categorical(cleaned)
    vec = to_feature_vector(encoded, expected_fields)
    scaled = scale_features(vec, scope=scope)

    rf = artifacts["rf"]
    sec = artifacts["sec"]

    rf_score = float(rf.predict_proba(scaled)[0][1])
    sec_score = float(sec.predict_proba(scaled)[0][1])
    clinical_fused = round(0.5 * rf_score + 0.5 * sec_score, 4)

    # Tree-level dispersion across Random Forest estimators for uncertainty interval
    tree_probs = np.array([est.predict_proba(scaled)[0][1] for est in rf.estimators_], dtype=float)
    ci_low = round(float(np.percentile(tree_probs, 2.5)), 4)
    ci_high = round(float(np.percentile(tree_probs, 97.5)), 4)
    model_spread = round(abs(rf_score - sec_score), 4)

    # Global Gini feature importance from RF
    global_importance = {
        feat: round(float(imp), 4)
        for feat, imp in sorted(
            zip(expected_fields, rf.feature_importances_),
            key=lambda kv: kv[1],
            reverse=True,
        )
    }

    return {
        "scope": scope,
        "feature_order": expected_fields,
        "cleaned_payload": cleaned,
        "imputed_fields": imputed_fields,
        "scaled_features": scaled,
        "rf_model": rf,
        "sec_model": sec,
        "rf_score": round(rf_score, 4),
        "secondary_score": round(sec_score, 4),
        "secondary_model_name": artifacts["secondary_model_name"],
        "clinical_fused_score": clinical_fused,
        "uncertainty": {
            "rf_tree_ci95_low": ci_low,
            "rf_tree_ci95_high": ci_high,
            "ensemble_disagreement": model_spread,
            "note": (
                "Probabilities reflect statistical patterns in a synthetic prototype cohort "
                "with inherent model uncertainty; they are not clinical diagnostic probabilities."
            ),
        },
        "global_importance": global_importance,
    }
