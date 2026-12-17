"""
Medical Image Preprocessing and CNN Classification Wrapper.

Supports ultrasound, embryo, and semen microscopy images (128x128x3 RGB).
IMPORTANT CLINICAL SAFETY RULE:
  - Loads trained Keras weights from `models/artifacts/cnn_model.h5` if present and TensorFlow is installed.
  - When no trained CNN model is available, this module validates and preprocesses the image and reports
    technical quality metadata (resolution, format, brightness/contrast) ONLY — it NEVER fabricates a
    diagnostic probability or fuses ordinary image statistics into the clinical risk prediction.
"""
import os
import sys
import numpy as np
from PIL import Image

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

CNN_PATH = os.path.join(config.MODEL_DIR, "cnn_model.h5")
INPUT_SHAPE = (128, 128, 3)

_keras_model = None
_tried_load = False


def get_cnn_status() -> dict:
    model = _try_load_keras_model()
    return {
        "cnn_available": model is not None,
        "cnn_model_path": CNN_PATH,
        "status": "trained_model_loaded" if model is not None else "unavailable_prototype",
        "message": (
            "Trained Keras CNN loaded and active for multimodal fusion."
            if model is not None
            else "Trained reproductive CNN weights (cnn_model.h5) are not bundled. Uploaded images are validated and preprocessed for technical quality metrics only and are NOT fused into clinical risk scores."
        ),
    }


def _try_load_keras_model():
    global _keras_model, _tried_load
    if _tried_load:
        return _keras_model
    _tried_load = True
    if not os.path.exists(CNN_PATH):
        return None
    try:
        from tensorflow.keras.models import load_model
        _keras_model = load_model(CNN_PATH)
    except Exception:
        _keras_model = None
    return _keras_model


def validate_and_preprocess_image(image_path: str) -> dict:
    """Verify image integrity via Pillow, compute technical stats, and return 128x128x3 array."""
    with Image.open(image_path) as raw_img:
        orig_w, orig_h = raw_img.size
        img_format = raw_img.format or "UNKNOWN"
        rgb = raw_img.convert("RGB").resize(INPUT_SHAPE[:2])
        arr = np.array(rgb, dtype=np.float32) / 255.0

    return {
        "array": arr,
        "original_dimensions": f"{orig_w}x{orig_h}",
        "preprocessed_shape": list(INPUT_SHAPE),
        "format": img_format,
        "mean_intensity": round(float(arr.mean()), 4),
        "contrast_std": round(float(arr.std()), 4),
    }


def analyze_image(image_path: str, image_type: str) -> dict:
    """
    Analyze an uploaded medical image.
    Only returns a diagnostic `cnn_score` when a real trained CNN model (`cnn_model.h5`) is loaded.
    """
    prep = validate_and_preprocess_image(image_path)
    model = _try_load_keras_model()

    base_info = {
        "image_type": image_type,
        "original_dimensions": prep["original_dimensions"],
        "preprocessed_shape": prep["preprocessed_shape"],
        "format": prep["format"],
        "technical_quality": {
            "mean_intensity": prep["mean_intensity"],
            "contrast_std": prep["contrast_std"],
            "note": "Technical image statistics for upload verification only; NOT a medical diagnosis.",
        },
    }

    if model is not None:
        batch = np.expand_dims(prep["array"], axis=0)
        pred = model.predict(batch, verbose=0)
        score = round(float(np.clip(np.ravel(pred)[0], 0.01, 0.99)), 4)
        base_info.update({
            "cnn_available": True,
            "cnn_score": score,
            "status": "classified_by_trained_cnn",
            "included_in_fusion": True,
            "summary": f"Trained CNN evaluated the {image_type} image with score {score:.4f}.",
        })
        return base_info

    base_info.update({
        "cnn_available": False,
        "cnn_score": None,
        "status": "cnn_model_unavailable",
        "included_in_fusion": False,
        "summary": (
            f"{image_type.capitalize()} image validated and preprocessed ({prep['original_dimensions']} -> 128x128x3 RGB). "
            "No trained CNN weights (cnn_model.h5) are loaded; diagnostic image classification and multimodal image fusion are unavailable."
        ),
    })
    return base_info
