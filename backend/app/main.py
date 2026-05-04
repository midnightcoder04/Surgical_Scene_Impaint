from __future__ import annotations

from functools import lru_cache
import base64
from io import BytesIO
from pathlib import Path
from typing import Any

import numpy as np
import tensorflow as tf
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image

MODEL_PATH = (
    Path(__file__).resolve().parents[2] / "models" / "improved_surgical_pix_generator.h5"
)

INTERPOLATION_MAP = {
    "bilinear": Image.Resampling.BILINEAR,
    "bicubic": Image.Resampling.BICUBIC,
    "nearest": Image.Resampling.NEAREST,
    "lanczos": Image.Resampling.LANCZOS,
}

app = FastAPI(
    title="SSI Generator Demo API",
    description="FastAPI service for running improved_surgical_pix_generator.h5",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@lru_cache(maxsize=1)
def load_generator() -> tf.keras.Model:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")
    return tf.keras.models.load_model(MODEL_PATH, compile=False)


def _normalize_image(arr: np.ndarray, mode: str) -> np.ndarray:
    if mode == "minus_one_to_one":
        return (arr / 127.5) - 1.0
    if mode == "zero_to_one":
        return arr / 255.0
    if mode == "none":
        return arr
    raise ValueError(f"Unsupported normalization mode: {mode}")


def _to_uint8_image(arr: np.ndarray) -> np.ndarray:
    # Generator output is expected in [-1, 1] with tanh activation.
    image = ((arr + 1.0) * 127.5).clip(0.0, 255.0)
    return image.astype(np.uint8)


def _encode_png_base64(arr: np.ndarray) -> str:
    image = Image.fromarray(arr)
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("ascii")


def preprocess_upload(
    upload: UploadFile,
    resize_width: int,
    resize_height: int,
    normalization: str,
    interpolation: str,
) -> np.ndarray:
    if interpolation not in INTERPOLATION_MAP:
        raise ValueError(f"Unsupported interpolation mode: {interpolation}")

    image_bytes = upload.file.read()
    if not image_bytes:
        raise ValueError(f"Uploaded file '{upload.filename}' is empty")

    image = Image.open(BytesIO(image_bytes)).convert("RGB")
    image = image.resize((resize_width, resize_height), INTERPOLATION_MAP[interpolation])
    arr = np.asarray(image, dtype=np.float32)
    arr = _normalize_image(arr, normalization)
    return np.expand_dims(arr, axis=0)


@app.get("/health")
def health() -> dict[str, Any]:
    model_exists = MODEL_PATH.exists()
    return {
        "status": "ok",
        "model_path": str(MODEL_PATH),
        "model_exists": model_exists,
    }


@app.get("/config")
def config() -> dict[str, Any]:
    return {
        "model": "improved_surgical_pix_generator.h5",
        "expected_input_shape": [256, 256, 3],
        "input_count": 1,
        "notebook_preprocessing": {
            "resize": [256, 256],
            "color_mode": "RGB",
            "normalization": "minus_one_to_one",
        },
        "interpolation_options": list(INTERPOLATION_MAP.keys()),
        "normalization_options": ["minus_one_to_one", "zero_to_one", "none"],
    }


@app.post("/predict")
def predict(
    source_image: UploadFile = File(...),
    resize_width: int = Form(256),
    resize_height: int = Form(256),
    normalization: str = Form("minus_one_to_one"),
    interpolation: str = Form("bilinear"),
) -> dict[str, Any]:
    if resize_width <= 0 or resize_height <= 0:
        raise HTTPException(status_code=400, detail="resize dimensions must be positive")

    if normalization not in {"minus_one_to_one", "zero_to_one", "none"}:
        raise HTTPException(status_code=400, detail="invalid normalization mode")

    try:
        model = load_generator()
    except FileNotFoundError as err:
        raise HTTPException(status_code=500, detail=str(err)) from err
    except Exception as err:  # pragma: no cover
        raise HTTPException(status_code=500, detail=f"Failed to load model: {err}") from err

    try:
        inp = preprocess_upload(
            source_image,
            resize_width=resize_width,
            resize_height=resize_height,
            normalization=normalization,
            interpolation=interpolation,
        )
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err)) from err
    except Exception as err:
        raise HTTPException(status_code=400, detail=f"Image preprocessing failed: {err}") from err

    try:
        pred = model.predict(inp, verbose=0)
        if isinstance(pred, list):
            pred = pred[0]

        output = np.array(pred[0], dtype=np.float32)
        output_uint8 = _to_uint8_image(output)
        output_base64 = _encode_png_base64(output_uint8)

        return {
            "summary": {
                "output_shape": [int(dim) for dim in output.shape],
                "pixel_mean": float(np.mean(output_uint8)),
                "pixel_std": float(np.std(output_uint8)),
                "pixel_min": int(np.min(output_uint8)),
                "pixel_max": int(np.max(output_uint8)),
            },
            "preprocessing": {
                "resize_width": resize_width,
                "resize_height": resize_height,
                "normalization": normalization,
                "interpolation": interpolation,
            },
            "generated_image_base64": output_base64,
        }
    except Exception as err:  # pragma: no cover
        raise HTTPException(status_code=500, detail=f"Inference failed: {err}") from err
