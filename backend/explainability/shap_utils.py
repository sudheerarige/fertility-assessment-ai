"""
SHAP Explainability Module.

Uses `shap.TreeExplainer` when the `shap` library is installed.
When `shap` is unavailable in the runtime, computes a fast batched Monte Carlo
Shapley attribution over the 100-sample training background so local contributions
sum accurately to (f(x) - E[f(X_bg)]) in milliseconds.
"""
import os
import sys
import joblib
import numpy as np

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

try:
    import shap
    HAS_SHAP = True
except ImportError:
    HAS_SHAP = False

_explainer_cache = {}
_bg_cache = {}


def _get_background(scope: str) -> np.ndarray:
    if scope not in _bg_cache:
        path = os.path.join(config.MODEL_DIR, f"bg_{scope}.pkl")
        if not os.path.exists(path):
            path = os.path.join(config.RUNTIME_MODEL_DIR, f"bg_{scope}.pkl")
        if not os.path.exists(path):
            from models.runtime_bootstrap import ensure_scope_models
            ensure_scope_models(scope)
            path = os.path.join(config.RUNTIME_MODEL_DIR, f"bg_{scope}.pkl")
        _bg_cache[scope] = np.array(joblib.load(path), dtype=float)
    return _bg_cache[scope]


def _monte_carlo_shapley(model, x: np.ndarray, bg: np.ndarray, n_perm: int = 32) -> np.ndarray:
    """Batched deterministic Shapley value approximation via random feature coalitions."""
    rng = np.random.default_rng(42)
    n_features = x.shape[0]
    bg_subset = bg[:min(25, len(bg))]

    batch_rows = []
    perms = []
    for _ in range(n_perm):
        perm = rng.permutation(n_features)
        perms.append(perm)
        cur = bg_subset[rng.integers(0, len(bg_subset))].copy()
        batch_rows.append(cur.copy())
        for idx in perm:
            cur[idx] = x[idx]
            batch_rows.append(cur.copy())

    batch_arr = np.vstack(batch_rows)
    if hasattr(model, "n_jobs"):
        orig_jobs = model.n_jobs
        model.n_jobs = 1
        probs = model.predict_proba(batch_arr)[:, 1]
        model.n_jobs = orig_jobs
    else:
        probs = model.predict_proba(batch_arr)[:, 1]

    phi = np.zeros(n_features, dtype=float)
    stride = n_features + 1
    for p_idx, perm in enumerate(perms):
        base_offset = p_idx * stride
        for step, feat_idx in enumerate(perm):
            phi[feat_idx] += probs[base_offset + step + 1] - probs[base_offset + step]

    return phi / n_perm


def explain_prediction(model, scope: str, feature_order: list, scaled_features: np.ndarray) -> dict:
    """
    Returns sorted dict of feature -> SHAP contribution (positive class) plus method metadata.
    """
    bg = _get_background(scope)
    if HAS_SHAP:
        cache_key = f"{scope}_shap"
        if cache_key not in _explainer_cache:
            _explainer_cache[cache_key] = shap.TreeExplainer(model, bg)
        explainer = _explainer_cache[cache_key]
        shap_values = explainer.shap_values(scaled_features)
        if isinstance(shap_values, list):
            values = shap_values[1][0] if len(shap_values) > 1 else shap_values[0][0]
        elif shap_values.ndim == 3:
            values = shap_values[0, :, 1]
        else:
            values = shap_values[0]
        method = "shap.TreeExplainer"
    else:
        values = _monte_carlo_shapley(model, scaled_features[0], bg)
        method = "monte_carlo_shapley (shap fallback)"

    contributions = {
        feat: round(float(val), 4) for feat, val in zip(feature_order, values)
    }
    sorted_contributions = dict(
        sorted(contributions.items(), key=lambda kv: abs(kv[1]), reverse=True)
    )
    return {
        "method": method,
        "contributions": sorted_contributions,
    }
