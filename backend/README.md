# Backend (FastAPI)

This service loads `models/improved_multiscale_discriminator.h5` and exposes an API for inference.

## Endpoints

- `GET /health`: API health and model-file check.
- `GET /config`: model input details and preprocessing defaults from the notebook.
- `POST /predict`: run discriminator inference from two images.

`/predict` accepts multipart form fields:

- `input_image` (file): model input image.
- `target_image` (file): paired target image.
- `resize_width` (int, default `256`)
- `resize_height` (int, default `256`)
- `normalization` (`minus_one_to_one` | `zero_to_one` | `none`, default `minus_one_to_one`)
- `interpolation` (`bilinear` | `bicubic` | `nearest` | `lanczos`, default `bilinear`)
- `apply_sigmoid` (bool, default `true`)
- `threshold` (float in `[0,1]`, default `0.5`)

## Run

1. Create venv and install requirements.
2. Start server:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
