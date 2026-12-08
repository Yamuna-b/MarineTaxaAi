from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import logging
from pathlib import Path
from functools import lru_cache
from dotenv import load_dotenv
import sys
import os

load_dotenv()

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

try:
    from scripts.ai_edna_pipeline import clean_sequence, KnownSpeciesClassifier
    PIPELINE_AVAILABLE = True
except Exception as e:
    print(f"Warning: Pipeline not available: {e}")
    PIPELINE_AVAILABLE = False
    clean_sequence = None
    KnownSpeciesClassifier = None

APP_NAME = os.getenv("APP_NAME", "MarineTaxaAi")
APP_ENV = os.getenv("APP_ENV", "development")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
DATABASE_URL = os.getenv("DATABASE_URL", "")
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", f"{FRONTEND_URL},{BACKEND_URL},http://localhost:3000,http://localhost:8000").split(",")
    if origin.strip()
]

app = FastAPI(
    title=APP_NAME,
    version="1.0",
    description="AI-Driven Deep-Sea eDNA Species Classification System",
    docs_url="/docs",
    openapi_url="/openapi.json"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if not CORS_ORIGINS else CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "edna_model.pkl"

class PredictRequest(BaseModel):
    sequence: str
    confidence_threshold: float = Field(default=0.7, ge=0.0, le=1.0)


class PredictResponse(BaseModel):
    predicted_species: str
    confidence: float
    decision: str
    novelty_score: float
    is_novel: bool


@app.get("/")
async def root():
    return {
        "service": APP_NAME,
        "version": "1.0",
        "status": "running",
        "environment": APP_ENV,
        "database_configured": bool(DATABASE_URL),
        "frontend_url": FRONTEND_URL,
        "backend_url": BACKEND_URL,
        "endpoints": {
            "health": "/health",
            "predict": "/predict",
            "config": "/config",
            "docs": "/docs",
            "openapi": "/openapi.json"
        }
    }


@app.get("/config")
async def runtime_config():
    return {
        "app_name": APP_NAME,
        "environment": APP_ENV,
        "frontend_url": FRONTEND_URL,
        "backend_url": BACKEND_URL,
        "database_url_configured": bool(DATABASE_URL),
    }


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": APP_NAME, "environment": APP_ENV}


@lru_cache(maxsize=1)
def get_classifier():
    if KnownSpeciesClassifier is None:
        return None
    if MODEL_PATH.exists():
        try:
            classifier = KnownSpeciesClassifier.load_from_pickle(str(MODEL_PATH))
            return classifier
        except Exception:
            logging.exception("Failed to load classification model at %s", MODEL_PATH)
            return None
    return None


@app.get("/ready")
async def readiness_check():
    if get_classifier() is None:
        raise HTTPException(status_code=503, detail="Classification model unavailable")
    return {"status": "ready", "service": APP_NAME}


@app.post("/predict", response_model=PredictResponse)
async def predict_sequence(payload: PredictRequest):
    if clean_sequence is None or KnownSpeciesClassifier is None:
        raise HTTPException(status_code=503, detail="Prediction pipeline not available")

    seq = payload.sequence.strip()
    if not seq:
        raise HTTPException(status_code=400, detail="`sequence` cannot be empty")

    cleaned = clean_sequence(seq)
    if not cleaned:
        raise HTTPException(status_code=400, detail="Invalid sequence text")

    classifier = get_classifier()
    if classifier is None:
        raise HTTPException(status_code=503, detail="Classification model unavailable")

    try:
        result = classifier.predict([cleaned])
        labels = result.get("labels", ["Unknown_species"])
        confidence_scores = result.get("confidence", [0.0])
        confidence = float(confidence_scores[0]) if len(confidence_scores) else 0.0
        predicted = str(labels[0]) if len(labels) else "Unknown_species"
        decision = predicted if confidence >= payload.confidence_threshold else "Unknown"
        is_novel = confidence < payload.confidence_threshold
        novelty_score = 1.0 - confidence if is_novel else confidence

        return PredictResponse(
            predicted_species=predicted,
            confidence=confidence,
            decision=decision,
            novelty_score=novelty_score,
            is_novel=is_novel,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "api.app:app",
        host="0.0.0.0",
        port=int(os.getenv("X_ZOHO_CATALYST_LISTEN_PORT", os.getenv("PORT", "8080"))),
        reload=False,
    )
