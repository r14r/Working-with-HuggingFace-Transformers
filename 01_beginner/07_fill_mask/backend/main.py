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

MODEL_NAME = "bert-base-uncased"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")
MASK_TOKEN = "[MASK]"

fill_mask_pipeline = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global fill_mask_pipeline
    logger.info(f"Loading model: {MODEL_NAME}")
    fill_mask_pipeline = pipeline(
        "fill-mask",
        model=MODEL_NAME,
        cache_dir=MODEL_CACHE,
    )
    logger.info("Model loaded successfully")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Fill Mask API",
    description="Masked language modelling using BERT base uncased",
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
    text: str = Field(
        ...,
        example="Paris is the [MASK] of France.",
        min_length=1,
    )
    top_k: int = Field(default=5, ge=1, le=20)


class Prediction(BaseModel):
    token_str: str
    score: float
    sequence: str


class PredictResponse(BaseModel):
    predictions: List[Prediction]


@app.get("/health")
def health():
    return {"status": "healthy", "app": "fill-mask"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if fill_mask_pipeline is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    if MASK_TOKEN not in request.text:
        raise HTTPException(
            status_code=422,
            detail=f"Input text must contain the mask token '{MASK_TOKEN}'",
        )
    try:
        results = fill_mask_pipeline(request.text, top_k=request.top_k)
        predictions = [
            Prediction(
                token_str=r["token_str"].strip(),
                score=round(float(r["score"]), 6),
                sequence=r["sequence"],
            )
            for r in results
        ]
        return PredictResponse(predictions=predictions)
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
