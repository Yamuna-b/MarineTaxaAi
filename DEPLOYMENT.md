# Deployment

The dashboard (`app.py`) is a Streamlit application. The JSON API (`api/app.py`)
is a separate FastAPI service; deploying the API does not serve the dashboard.
Use Python 3.12. The checked-in model (`models/edna_model.pkl`) was saved with
`scikit-learn==1.7.2`; keep that version unless you retrain the model.

## Streamlit Dashboard

For Streamlit Community Cloud, select this repository with `app.py` as the
entrypoint and Python 3.12. Root `requirements.txt` installs all dashboard and
pipeline dependencies.

For a container host, build and run the included `Dockerfile`:

```sh
docker build -t marine-taxa-ai .
docker run --rm -p 8501:8501 marine-taxa-ai
```

Use `/_stcore/health` for the Streamlit health check.

## FastAPI Inference Service

`vercel.json` routes requests to `api/app.py` using `api/requirements.txt` so
API deployments avoid heavy dashboard packages.

For container or standard Python hosts:

```sh
docker build -f Dockerfile.api -t marine-taxa-api .
docker run --rm -p 8080:8080 marine-taxa-api
```

Or run directly:

```sh
pip install -r api/requirements.txt
python -m uvicorn api.app:app --host 0.0.0.0 --port 8080
```

Validate `/ready` and `POST /predict` after startup:

```sh
curl http://localhost:8080/ready
curl -X POST http://localhost:8080/predict -H "Content-Type: application/json" -d '{"sequence":"ATCGATCGATCGATCG","confidence_threshold":0.7}'
```
