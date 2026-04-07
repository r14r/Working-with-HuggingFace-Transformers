import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from transformers import pipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_NAME = "distilbert-base-cased-distilled-squad"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")

qa_pipeline = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global qa_pipeline
    logger.info(f"Loading model: {MODEL_NAME}")
    qa_pipeline = pipeline(
        "question-answering",
        model=MODEL_NAME,
        cache_dir=MODEL_CACHE,
    )
    logger.info("Model loaded successfully")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Question Answering API",
    description="Extractive QA using DistilBERT distilled on SQuAD",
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
    question: str = Field(..., example="Where was Barack Obama born?", min_length=1)
    context: str = Field(
        ...,
        example="Barack Obama was born in Hawaii in 1961.",
        min_length=1,
    )


class PredictResponse(BaseModel):
    answer: str
    score: float
    start: int
    end: int


@app.get("/health")
def health():
    return {"status": "healthy", "app": "question-answering"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if qa_pipeline is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    try:
        result = qa_pipeline(question=request.question, context=request.context)
        return PredictResponse(
            answer=result["answer"],
            score=round(float(result["score"]), 6),
            start=result["start"],
            end=result["end"],
        )
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
