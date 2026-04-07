import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from transformers import pipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_NAME = "facebook/bart-large-cnn"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")

summarizer = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global summarizer
    logger.info(f"Loading model: {MODEL_NAME}")
    summarizer = pipeline(
        "summarization",
        model=MODEL_NAME,
        cache_dir=MODEL_CACHE,
    )
    logger.info("Model loaded successfully")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Text Summarization API",
    description="Abstractive summarization using BART large fine-tuned on CNN/DailyMail",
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
    text: str = Field(..., example="Long article text here...", min_length=50)
    max_length: int = Field(default=150, ge=10, le=1024)
    min_length: int = Field(default=30, ge=5, le=512)


class PredictResponse(BaseModel):
    summary: str


@app.get("/health")
def health():
    return {"status": "healthy", "app": "text-summarization"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if summarizer is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    if request.min_length >= request.max_length:
        raise HTTPException(
            status_code=422, detail="min_length must be less than max_length"
        )
    try:
        result = summarizer(
            request.text,
            max_length=request.max_length,
            min_length=request.min_length,
            do_sample=False,
        )
        return PredictResponse(summary=result[0]["summary_text"])
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
