# Quickstart (Windows)

This guide helps you run the project on Windows.

## Prerequisites

- Python 3.11+
- Node.js 18+
- npm (comes with Node.js)


## 1) Create and activate Python virtual environment

From the project root:

```powershell
python -m venv .venv
.venv\Scripts\Activate
```


## 2) Install backend dependencies

```powershell
pip install -r backend\requirements.txt
```

## 3) Run backend API

```powershell
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at:

- http://127.0.0.1:8000
- Health check: http://127.0.0.1:8000/health
- API docs: http://127.0.0.1:8000/docs

## 4) Run frontend (new terminal)

Open a second PowerShell terminal from the project root.

```powershell
cd frontend
npm install
npm run dev
```

Frontend will be available at the URL shown in terminal (typically http://localhost:5173).

## Useful commands

- Deactivate virtual environment:

```powershell
deactivate
```

- Reinstall backend dependencies:

```powershell
pip install --upgrade pip
pip install -r backend\requirements.txt
```