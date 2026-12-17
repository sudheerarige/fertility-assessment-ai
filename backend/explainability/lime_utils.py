"""
LIME Local Explainability Module.

Uses `lime.lime_tabular.LimeTabularExplainer` when installed.
When `lime` is unavailable in the runtime, fits an interpretable local weighted
Ridge linear surrogate over Gaussian perturbations around the patient vector.
"""
import os
import sys
import joblib
import numpy as np
from sklearn.linear_model import Ridge

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

try:
    from lime.lime_tabular import LimeTabularExplainer
    HAS_LIME = True
except ImportError:
    HAS_LIME = False

_explainer_cache = {}


def _get_background(scope: str) -> np.ndarray:
    path = os.path.join(config.MODEL_DIR, f"bg_{scope}.pkl")
    if not os.path.exists(path):
        path = os.path.join(config.RUNTIME_MODEL_DIR, f"bg_{scope}.pkl")
    if not os.path.exists(path):
        from models.runtime_bootstrap import ensure_scope_models
        ensure_scope_models(scope)
        path = os.path.join(config.RUNTIME_MODEL_DIR, f"bg_{scope}.pkl")
    return np.array(joblib.load(path), dtype=float)


def _local_ridge_surrogate(model, x: np.ndarray, bg: np.ndarray, feature_order: list, num_features: int = 8):
    rng = np.random.default_rng(42)
    n_samples = 400
    stds = np.std(bg, axis=0)
    stds = np.where(stds < 1e-6, 1.0, stds)

    perturb = x + rng.normal(0.0, 0.35, size=(n_samples, len(x))) * stds
    perturb[0] = x
    probs = model.predict_proba(perturb)[:, 1]

    dists = np.linalg.norm((perturb - x) / stds, axis=1)
    kernel_width = np.sqrt(len(x)) * 0.75
    weights = np.exp(-(dists ** 2) / (kernel_width ** 2))

    ridge = Ridge(alpha=1.0, random_state=42)
    ridge.fit(perturb, probs, sample_weight=weights)

    # Format interpretable local rules referencing standardized direction
    rules = []
    coefs = ridge.coef_
    order = np.argsort(np.abs(coefs))[::-1][:num_features]
    for idx in order:
        feat = feature_order[idx]
        z_val = float(x[idx])
        w = round(float(coefs[idx]), 4)
        direction = "above cohort avg" if z_val >= 0 else "below cohort avg"
        rules.append([f"{feat} ({direction}, z={z_val:+.2f})", w])
    return rules


def explain_prediction(
    model,
    scope: str,
    feature_order: list,
    scaled_features: np.ndarray,
    num_features: int = 8,
) -> dict:
    bg = _get_background(scope)
    if HAS_LIME:
        if scope not in _explainer_cache:
            _explainer_cache[scope] = LimeTabularExplainer(
                training_data=bg,
                feature_names=feature_order,
                class_names=["low_probability", "high_probability"],
                mode="classification",
                random_state=42,
            )
        exp = _explainer_cache[scope].explain_instance(
            scaled_features[0],
            model.predict_proba,
            num_features=num_features,
        )
        rules = [[rule, round(float(w), 4)] for rule, w in exp.as_list()]
        method = "lime.LimeTabularExplainer"
    else:
        rules = _local_ridge_surrogate(model, scaled_features[0], bg, feature_order, num_features)
        method = "local_ridge_surrogate (lime fallback)"

    return {
        "method": method,
        "explanation": rules,
        "predicted_proba": [round(float(p), 4) for p in model.predict_proba(scaled_features)[0]],
    }
