import os
import logging
from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from transformers import pipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_NAME = "distilbert-base-uncased-finetuned-sst-2-english"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")

classifier = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global classifier
    logger.info(f"Loading model: {MODEL_NAME}")
    classifier = pipeline(
        "sentiment-analysis",
        model=MODEL_NAME,
        cache_dir=MODEL_CACHE,
    )
    logger.info("Model loaded successfully")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Sentiment Analysis API",
    description="Sentiment analysis using DistilBERT fine-tuned on SST-2",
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
    text: str = Field(..., example="I love this product!", min_length=1)


class PredictResponse(BaseModel):
    label: str
    score: float


class BatchPredictRequest(BaseModel):
    texts: List[str] = Field(..., example=["I love this!", "This is terrible."])


class BatchPredictResponse(BaseModel):
    results: List[PredictResponse]


@app.get("/health")
def health():
    return {"status": "healthy", "app": "sentiment-analysis"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if classifier is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    try:
        result = classifier(request.text)[0]
        return PredictResponse(label=result["label"], score=round(result["score"], 6))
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
        results = classifier(request.texts)
        return BatchPredictResponse(
            results=[
                PredictResponse(label=r["label"], score=round(r["score"], 6))
                for r in results
            ]
        )
    except Exception as e:
        logger.error(f"Batch prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
