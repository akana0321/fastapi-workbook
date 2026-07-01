# FastAPI Workbook

This repository contains a minimal FastAPI application.

## Run Locally

1. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Start the server:

```powershell
uvicorn main:app --reload
```

4. Visit:

- `http://127.0.0.1:8000`
- `http://127.0.0.1:8000/docs`

## Endpoints

- `GET /` - health status
- `GET /health` - simple health check
