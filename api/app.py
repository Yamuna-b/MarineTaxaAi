from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pathlib import Path
from functools import lru_cache
import sys
import os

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

app = FastAPI(
    title="MarineTaxaAi API",
    version="1.0",
    description="AI-Driven Deep-Sea eDNA Species Classification System",
    docs_url="/docs",
    openapi_url="/openapi.json"
)

MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "edna_model.pkl"

class PredictRequest(BaseModel):
    sequence: str
    confidence_threshold: float = 0.7


class PredictResponse(BaseModel):
    predicted_species: str
    confidence: float
    decision: str
    novelty_score: float
    is_novel: bool


@app.get("/")
async def root():
    return {
        "service": "MarineTaxaAi API",
        "version": "1.0",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "predict": "/predict",
            "docs": "/docs",
            "openapi": "/openapi.json"
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "MarineTaxaAi API"}


@lru_cache(maxsize=1)
def get_classifier():
    if KnownSpeciesClassifier is None:
        return None
    if MODEL_PATH.exists():
        try:
            classifier = KnownSpeciesClassifier.load_from_pickle(str(MODEL_PATH))
            return classifier
        except Exception:
            return None
    return None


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
        # fallback response with predicted unknown
        return PredictResponse(
            predicted_species="Unknown_species",
            confidence=0.0,
            decision="Unknown",
            novelty_score=1.0,
            is_novel=True,
        )

    try:
        result = classifier.predict([cleaned])
        labels = result.get("labels", ["Unknown_species"])
        confidence_scores = result.get("confidence", [0.0])
        confidence = float(confidence_scores[0]) if confidence_scores else 0.0
        predicted = labels[0] if labels else "Unknown_species"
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
