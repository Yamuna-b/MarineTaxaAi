# Zoho Catalyst deployment plan for MarineTaxaAi

## What the project is today

This repository is not a single standalone Catalyst app yet. The working runtime is:

- Python web API in [api/app.py](api/app.py)
- Streamlit dashboard in [app.py](app.py)
- Python ML pipeline scripts under [scripts](scripts)
- Model artifacts under [models](models)
- Dependency list in [requirements.txt](requirements.txt)

The API is already FastAPI-based and exposes:

- `/` root metadata
- `/health` readiness
- `/predict` model inference endpoint

## Deployment reality check

Zoho Catalyst is a serverless platform, but this repo is a Python project with a FastAPI service plus a Streamlit UI. That means it is not a drop-in Catalyst project as-is.

The practical approach is:

1. Deploy the ML prediction API as the main serverless service.
2. Keep the Streamlit dashboard for local use or move it to a separate frontend environment.
3. Expose only the API from Catalyst for production use.

This is the most reliable way to deploy the scientific model without breaking the codebase.

## Recommended architecture

- Primary production API: Zoho Catalyst serverless function / HTTP service
- Model access: use the files already in [models](models)
- Data access: read-only access to model and config files from the mounted workspace
- Public exposure: `/health` and `/predict` endpoints only
- Frontend: optional external UI, or leave Streamlit locally

## Required compatibility changes before deployment

### 1) Make file paths platform-safe

The code uses local filesystem paths such as model loading from `models/edna_model.pkl` and sequence processing scripts. In Catalyst, keep all model files relative to the app directory and avoid assumptions about the local machine path root.

Use a single helper such as:

```python
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "edna_model.pkl"
```

This is already aligned with the current implementation in [api/app.py](api/app.py).

### 2) Keep only the API runtime in production

The Streamlit dashboard in [app.py](app.py) should not be the deployment target. Catalyst is better suited for a lightweight HTTP API rather than a full Streamlit UI. Keep:

- [api/app.py](api/app.py) as the production entry point
- [scripts](scripts) for model pipeline logic
- [app.py](app.py) as a local dashboard only

### 3) Add environment configuration

Add environment variables for:

```bash
APP_ENV=production
MODEL_PATH=/workspace/models/edna_model.pkl
CONFIDENCE_THRESHOLD=0.7
HOST=0.0.0.0
PORT=8080
```

This avoids hard-coded paths and makes deployment portable.

### 4) Validate the health and prediction endpoints

The production API should support:

- `GET /health` => service status
- `GET /` => service metadata
- `POST /predict` => sequence inference JSON

The existing API in [api/app.py](api/app.py) already matches this shape.

## Suggested Catalyst deployment pattern

### Option A — Best fit if Catalyst supports Python runtime

If your Catalyst environment supports Python functions or Python web apps, deploy the FastAPI service directly from [api/app.py](api/app.py) and keep the runtime command as:

```bash
uvicorn api.app:app --host 0.0.0.0 --port 8080
```

This is the cleanest route because the application already exposes a FastAPI app object.

### Option B — If Catalyst only supports Node-based serverless functions

Create a lightweight Node service that proxies to the Python prediction backend or invokes Python scripts from a function. The Node service must:

- accept HTTP requests
- validate the JSON body
- call Python inference via a subprocess
- return JSON results

This is a fallback, not the preferred path.

## Minimal production checklist

Before pushing to Zoho Catalyst, verify:

- model file exists under [models](models)
- required Python dependencies are installed
- app loads without local machine-specific paths
- `/health` returns `200 OK`
- `/predict` accepts a `sequence` payload and returns a valid response
- CORS is allowed for the frontend if needed
- logs are clear for model-loading failures

## Example request payload

```json
{
  "sequence": "ATGCGTACGTAGCTAGCTAGC",
  "confidence_threshold": 0.7
}
```

Example response:

```json
{
  "predicted_species": "SpeciesX",
  "confidence": 0.92,
  "decision": "SpeciesX",
  "novelty_score": 0.08,
  "is_novel": false
}
```

## Recommendation

Yes, this project can be deployed to Zoho Catalyst, but only after converting it from a local Python app into a Catalyst-compatible API service. The current codebase is close, but not production-ready for direct deploy without a small compatibility pass.

The next concrete step is:

1. package the FastAPI app as the Catalyst app entry point
2. remove or isolate Streamlit from the deploy target
3. upload the model files and runtime environment
4. test `/health` and `/predict` in Catalyst

## Important note

I cannot push to your Zoho account from here without Catalyst credentials and project access. The repo is ready for the migration path, but the actual live deployment must be performed from your Zoho Catalyst workspace.

If you want, the next step is to convert the project into a Catalyst-ready API package and produce the exact deployment files for your Zoho environment.
