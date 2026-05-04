# SSI Model Demo: Frontend + Backend Implementation Summary

## What Was Implemented

A full local demo stack was created for `models/improved_multiscale_discriminator.h5`:

- **Backend:** FastAPI API that loads the discriminator model and runs inference on two uploaded images.
- **Frontend:** React app (Vite) with upload controls and preprocessing settings.
- **Environment setup:** Dedicated backend virtual environment with required dependencies installed.
- **Validation:** Frontend production build and backend import smoke test were run successfully.

## Notebook Rules Applied

From `ssi-2.ipynb`, the implementation follows:

- Input shape: **256 x 256 x 3**
- Two inputs required by discriminator: `input_image` and `target_image`
- Default normalization: **[-1, 1]**, i.e. `(img / 127.5) - 1`

These defaults are reflected in both backend behavior and frontend UI controls.

## Files Created and Purpose

### Backend

- `backend/app/main.py`
  - FastAPI service entrypoint.
  - Loads `models/improved_multiscale_discriminator.h5` with `compile=False`.
  - Exposes:
    - `GET /health`
    - `GET /config`
    - `POST /predict`
  - Implements image preprocessing controls:
    - resize width/height
    - interpolation mode
    - normalization mode
    - optional sigmoid application
    - threshold-based positive ratio

- `backend/requirements.txt`
  - Python dependencies for serving the model:
    - FastAPI
    - Uvicorn
    - TensorFlow
    - NumPy
    - Pillow
    - python-multipart

- `backend/README.md`
  - Backend endpoint and run documentation.

- `backend/.gitignore`
  - Ignores virtual environment and Python cache files.

### Frontend

- `frontend/src/App.jsx`
  - Complete UI for model demo:
    - upload input/target images
    - preprocessing controls
    - run inference action
    - error handling
    - output summary and patch-map heatmap rendering

- `frontend/src/App.css`
  - UI component styling:
    - responsive layout
    - upload cards
    - control grids
    - metrics cards
    - patch-map heatmap style

- `frontend/src/index.css`
  - Global visual theme and typography.

- `frontend/.env.example`
  - Documents API base URL variable:
    - `VITE_API_BASE_URL=http://localhost:8000`

### Root

- `IMPLEMENTATION_SUMMARY.md`
  - This implementation overview and file map.

## Environment Setup Completed

A backend virtual environment was created and dependencies installed:

- Path: `backend/.venv`
- Install status: success

## Validation Completed

- Frontend build:
  - `npm run build` in `frontend/` succeeded.
- Backend smoke test:
  - `python -c "from app.main import app; print('backend-import-ok')"` in `backend/.venv` succeeded.

## How To Run

### 1) Start Backend

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2) Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Optional frontend env file:

```bash
cp .env.example .env
```

Then open the Vite URL shown in terminal.

## API Contract Used by Frontend

`POST /predict` multipart form fields:

- `input_image` (file)
- `target_image` (file)
- `resize_width` (int)
- `resize_height` (int)
- `normalization` (`minus_one_to_one` | `zero_to_one` | `none`)
- `interpolation` (`bilinear` | `bicubic` | `nearest` | `lanczos`)
- `apply_sigmoid` (bool)
- `threshold` (float [0,1])

Response includes:

- summary statistics (`score_mean`, `score_std`, `score_min`, `score_max`, `positive_ratio`, `map_shape`)
- preprocessing echo
- `patch_map` matrix for heatmap rendering
