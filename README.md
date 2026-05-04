# SSI Model Demo

A full-stack web application for demonstrating a TensorFlow-based Multiscale Discriminator model. The project includes a FastAPI backend service for model inference and a React frontend for uploading images and visualizing predictions.

## Project Overview

This project demonstrates:
- **Backend API**: FastAPI service that loads and serves a pre-trained discriminator model (`improved_multiscale_discriminator.h5`)
- **Frontend UI**: React application (Vite) for uploading images, configuring preprocessing, and viewing results
- **Model Inference**: Image-to-image discrimination with customizable preprocessing and normalization options
- **Heatmap Visualization**: Patch-map heatmap rendering for discriminator output

## Project Structure

```
.
├── backend/                                    # FastAPI backend service
│   ├── app/
│   │   └── main.py                            # FastAPI application & inference logic
│   ├── requirements.txt                        # Python dependencies
│   └── README.md                               # Backend documentation
├── frontend/                                   # React/Vite frontend
│   ├── src/
│   │   ├── App.jsx                            # Main React component
│   │   ├── App.css                            # Component styles
│   │   ├── index.css                          # Global styles
│   │   └── main.jsx                           # Entry point
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── README.md                               # Frontend documentation
├── models/                                     # ML models (gitignored)
│   └── improved_multiscale_discriminator.h5   # Pre-trained discriminator model
├── ssi-2.ipynb                                # Jupyter notebook with model training/testing
├── IMPLEMENTATION_SUMMARY.md                  # Detailed implementation notes
└── quickstart.md                              # Quick start guide (Windows)
```

## Prerequisites

- **Python 3.11+**
- **Node.js 18+** (includes npm)
- **pip** (Python package manager)

## Installation

### 1. Clone and Navigate to Project

```bash
cd /path/to/25_SSI
```

### 2. Set Up Backend

#### Create Python Virtual Environment

```bash
python3 -m venv backend/.venv
source backend/.venv/bin/activate
```

#### Install Backend Dependencies

```bash
pip install -r backend/requirements.txt
```

### 3. Set Up Frontend

#### Install Frontend Dependencies

```bash
cd frontend
npm install
cd ..
```

## Running the Application

### Start Backend API

In terminal 1:

```bash
source backend/.venv/bin/activate
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Backend will be available at:**
- API: http://localhost:8000
- Health Check: http://localhost:8000/health
- API Docs (Swagger): http://localhost:8000/docs

### Start Frontend Application

In terminal 2:

```bash
cd frontend
npm run dev
```

**Frontend will be available at:** http://localhost:5173 (or URL shown in terminal output)

## Using the Application

1. Open the frontend in your browser (http://localhost:5173)
2. Upload two images:
   - **Input Image**: First image to process
   - **Target Image**: Reference image for comparison
3. Configure preprocessing options:
   - **Resize Dimensions**: Width and height for image resizing (default: 256x256)
   - **Interpolation Mode**: Resize algorithm (default: bilinear)
   - **Normalization**: Value range for normalization (default: [-1, 1])
   - **Apply Sigmoid**: Optional sigmoid post-processing (default: off)
4. Click **Run Inference** to process the images
5. View results:
   - Discrimination scores
   - Patch-map heatmap visualization
   - Processing metrics

## API Endpoints

### GET `/health`
Health check endpoint.

**Response:**
```json
{"status": "ok"}
```

### GET `/config`
Get the model configuration and default preprocessing settings.

**Response:**
```json
{
  "input_shape": [256, 256, 3],
  "default_normalization": [-1, 1],
  "default_interpolation": "bilinear"
}
```

### POST `/predict`
Run inference on uploaded images.

**Request:**
- `input_image`: Image file (FormData)
- `target_image`: Image file (FormData)
- `resize_width`: Integer (optional, default: 256)
- `resize_height`: Integer (optional, default: 256)
- `interpolation`: String (optional, default: "bilinear")
- `normalization_min`: Float (optional, default: -1)
- `normalization_max`: Float (optional, default: 1)
- `apply_sigmoid`: Boolean (optional, default: false)
- `positive_threshold`: Float (optional, default: 0.5)

**Response:**
```json
{
  "discrimination_score": 0.85,
  "patch_map": [[...], [...], ...],
  "positive_ratio": 0.78,
  "processing_time_ms": 234
}
```

## Model Details

- **Model File**: `models/improved_multiscale_discriminator.h5`
- **Input Shape**: 256 × 256 × 3 (RGB images)
- **Inputs**: Requires two images (input_image and target_image)
- **Default Normalization**: [-1, 1] (i.e., `(img / 127.5) - 1`)
- **Output**: Discrimination scores with patch-level predictions

For more details, see [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md).

## Development

### Backend Development

- FastAPI automatically reloads on file changes when `--reload` flag is used
- API documentation available at http://localhost:8000/docs
- Check `backend/requirements.txt` for dependencies
- See [backend/README.md](backend/README.md) for detailed backend info

### Frontend Development

- Vite development server with hot module replacement (HMR)
- Build production bundle: `npm run build`
- Preview build: `npm run preview`
- Lint code: `npm run lint`
- Set `VITE_API_BASE_URL` environment variable to change backend URL

## Deactivating Virtual Environment

When you're done working, deactivate the Python virtual environment:

```bash
deactivate
```

## Troubleshooting

### Backend Import Error
If you encounter import errors, ensure the virtual environment is activated:
```bash
source backend/.venv/bin/activate
```

### Port Already in Use
If port 8000 or 5173 is already in use:
```bash
# Change backend port
uvicorn app.main:app --port 8001

# Change frontend port (in frontend/.env or via CLI)
npm run dev -- --port 5174
```

### Model File Missing
Ensure `models/improved_multiscale_discriminator.h5` exists. The models folder is gitignored, so you may need to download or train the model separately.

## Documentation

- [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - Detailed implementation notes
- [backend/README.md](backend/README.md) - Backend API documentation
- [frontend/README.md](frontend/README.md) - Frontend documentation
- [quickstart.md](quickstart.md) - Quick start guide (Windows)

## License

Check project files for license information.
