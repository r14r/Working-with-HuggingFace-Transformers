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

MODEL_NAME = "facebook/bart-large-mnli"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")

zsc_pipeline = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global zsc_pipeline
    logger.info(f"Loading model: {MODEL_NAME}")
    zsc_pipeline = pipeline(
        "zero-shot-classification",
        model=MODEL_NAME,
        cache_dir=MODEL_CACHE,
    )
    logger.info("Model loaded successfully")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Zero-Shot Classification API",
    description="Zero-shot text classification using BART large fine-tuned on MNLI",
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
    text: str = Field(..., example="Apple just announced a new iPhone", min_length=1)
    candidate_labels: List[str] = Field(
        ...,
        example=["technology", "sports", "politics", "entertainment"],
        min_length=1,
    )
    multi_label: bool = Field(default=False)


class PredictResponse(BaseModel):
    sequence: str
    labels: List[str]
    scores: List[float]


@app.get("/health")
def health():
    return {"status": "healthy", "app": "zero-shot-classification"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if zsc_pipeline is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    if not request.candidate_labels:
        raise HTTPException(status_code=422, detail="candidate_labels cannot be empty")
    try:
        result = zsc_pipeline(
            request.text,
            candidate_labels=request.candidate_labels,
            multi_label=request.multi_label,
        )
        return PredictResponse(
            sequence=result["sequence"],
            labels=result["labels"],
            scores=[round(float(s), 6) for s in result["scores"]],
        )
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
