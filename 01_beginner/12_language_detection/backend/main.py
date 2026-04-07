import os
import logging
from contextlib import asynccontextmanager
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from transformers import pipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_NAME = "papluca/xlm-roberta-base-language-detection"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")

LANGUAGE_NAMES = {
    "ar": "Arabic",
    "bg": "Bulgarian",
    "de": "German",
    "el": "Greek",
    "en": "English",
    "es": "Spanish",
    "fr": "French",
    "hi": "Hindi",
    "it": "Italian",
    "ja": "Japanese",
    "nl": "Dutch",
    "pl": "Polish",
    "pt": "Portuguese",
    "ru": "Russian",
    "sw": "Swahili",
    "th": "Thai",
    "tr": "Turkish",
    "ur": "Urdu",
    "vi": "Vietnamese",
    "zh": "Chinese",
}

classifier = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global classifier
    logger.info(f"Loading model: {MODEL_NAME}")
    classifier = pipeline(
        "text-classification",
        model=MODEL_NAME,
        cache_dir=MODEL_CACHE,
        top_k=None,
    )
    logger.info("Model loaded successfully")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Language Detection API",
    description="Language detection using XLM-RoBERTa fine-tuned for language identification",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PredictRequest(BaseModel):
    text: str = Field(..., example="Bonjour, comment allez-vous?", min_length=1)


class LanguageScore(BaseModel):
    language: str
    language_name: str
    score: float


class PredictResponse(BaseModel):
    language: str
    language_name: str
    score: float
    all_scores: List[LanguageScore]


class BatchPredictRequest(BaseModel):
    texts: List[str] = Field(..., example=["Hello world", "Bonjour le monde"])


class BatchPredictResponse(BaseModel):
    results: List[PredictResponse]


def build_response(scores: List[dict]) -> PredictResponse:
    sorted_scores = sorted(scores, key=lambda x: x["score"], reverse=True)
    top = sorted_scores[0]
    lang_code = top["label"]
    all_scores = [
        LanguageScore(
            language=s["label"],
            language_name=LANGUAGE_NAMES.get(s["label"], s["label"]),
            score=round(s["score"], 6),
        )
        for s in sorted_scores
    ]
    return PredictResponse(
        language=lang_code,
        language_name=LANGUAGE_NAMES.get(lang_code, lang_code),
        score=round(top["score"], 6),
        all_scores=all_scores,
    )


@app.get("/health")
def health():
    return {"status": "healthy", "app": "language-detection"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if classifier is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    try:
        scores = classifier(request.text)[0]
        return build_response(scores)
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/predict/batch", response_model=BatchPredictResponse)
def predict_batch(request: BatchPredictRequest):
    if classifier is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    if not request.texts:
        raise HTTPException(status_code=422, detail="texts list cannot be empty")
    try:
        batch_scores = classifier(request.texts)
        results = [build_response(scores) for scores in batch_scores]
        return BatchPredictResponse(results=results)
    except Exception as e:
        logger.error(f"Batch prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
