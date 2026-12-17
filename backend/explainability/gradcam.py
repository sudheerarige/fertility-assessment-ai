"""
Grad-CAM Visual Explainability Module.

Computes genuine gradient-weighted class activation mapping (Selvaraju et al., ICCV 2017)
on the last convolutional layer of `models/artifacts/cnn_model.h5` when a trained Keras CNN
is loaded. NEVER generates misleading placeholder heatmaps when no trained CNN exists.
"""
import os
import sys
import numpy as np
from PIL import Image

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.image_model import INPUT_SHAPE, _try_load_keras_model, validate_and_preprocess_image


def generate_gradcam(image_path: str, output_dir: str, filename_prefix: str) -> dict:
    """
    Returns {"available": bool, "gradcam_path": str|None, "message": str}.
    """
    model = _try_load_keras_model()
    if model is None:
        return {
            "available": False,
            "gradcam_path": None,
            "message": (
                "Grad-CAM heatmap unavailable because no trained Keras CNN (cnn_model.h5) is loaded. "
                "Placeholder colormaps are disabled to prevent misleading visual diagnosis."
            ),
        }

    try:
        import tensorflow as tf
        import matplotlib.cm as cm

        conv_layers = [l.name for l in model.layers if "conv" in l.name.lower()]
        if not conv_layers:
            return {
                "available": False,
                "gradcam_path": None,
                "message": "Loaded Keras model does not expose a Conv2D layer for Grad-CAM.",
            }

        last_conv = conv_layers[-1]
        grad_model = tf.keras.models.Model(
            [model.inputs], [model.get_layer(last_conv).output, model.output]
        )
        prep = validate_and_preprocess_image(image_path)
        batch = np.expand_dims(prep["array"], axis=0)

        with tf.GradientTape() as tape:
            conv_outputs, preds = grad_model(batch)
            loss = preds[:, 0]

        grads = tape.gradient(loss, conv_outputs)
        pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
        heatmap = tf.reduce_sum(tf.multiply(pooled_grads, conv_outputs[0]), axis=-1)
        heatmap = np.maximum(heatmap.numpy(), 0)
        if heatmap.max() > 0:
            heatmap /= heatmap.max()

        heatmap_resized = np.array(
            Image.fromarray((heatmap * 255).astype(np.uint8)).resize(INPUT_SHAPE[:2])
        ) / 255.0
        colored = cm.jet(heatmap_resized)[:, :, :3]
        overlay = np.clip(0.55 * prep["array"] + 0.45 * colored, 0.0, 1.0)
        out_path = os.path.join(output_dir, f"{filename_prefix}_gradcam.png")
        Image.fromarray((overlay * 255).astype(np.uint8)).save(out_path)
        return {
            "available": True,
            "gradcam_path": out_path,
            "message": f"Grad-CAM generated from convolutional layer '{last_conv}'.",
        }
    except Exception as exc:
        return {
            "available": False,
            "gradcam_path": None,
            "message": f"Grad-CAM computation could not complete: {exc}",
        }
