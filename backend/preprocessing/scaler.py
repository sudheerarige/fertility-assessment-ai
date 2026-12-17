"""StandardScaler loader and transform helper per assessment scope."""
import os
import sys
import joblib
import numpy as np

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

_scaler_cache = {}


def get_scaler(scope: str = "couple"):
    if scope not in _scaler_cache:
        path = os.path.join(config.MODEL_DIR, f"scaler_{scope}.pkl")
        if not os.path.exists(path):
            path = os.path.join(config.RUNTIME_MODEL_DIR, f"scaler_{scope}.pkl")
        if not os.path.exists(path):
            from models.runtime_bootstrap import ensure_scope_models
            ensure_scope_models(scope)
            path = os.path.join(config.RUNTIME_MODEL_DIR, f"scaler_{scope}.pkl")
        _scaler_cache[scope] = joblib.load(path)
    return _scaler_cache[scope]


def scale_features(feature_vector: list, scope: str = "couple") -> np.ndarray:
    scaler = get_scaler(scope)
    arr = np.array(feature_vector, dtype=float).reshape(1, -1)
    return scaler.transform(arr)
