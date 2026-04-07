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

MODEL_NAME = "Jean-Baptiste/roberta-large-ner-english"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")

token_classifier = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global token_classifier
    logger.info(f"Loading model: {MODEL_NAME}")
    token_classifier = pipeline(
        "token-classification",
        model=MODEL_NAME,
        aggregation_strategy="simple",
        cache_dir=MODEL_CACHE,
    )
    logger.info("Model loaded successfully")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Token Classification API",
    description="Token classification / NER using RoBERTa large fine-tuned on English NER",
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
        example="Hugging Face is based in New York City.",
        min_length=1,
    )


class Token(BaseModel):
    word: str
    label: str
    score: float
    start: int
    end: int


class PredictResponse(BaseModel):
    tokens: List[Token]


@app.get("/health")
def health():
    return {"status": "healthy", "app": "token-classification"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if token_classifier is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    try:
        results = token_classifier(request.text)
        tokens = [
            Token(
                word=ent["word"],
                label=ent["entity_group"],
                score=round(float(ent["score"]), 6),
                start=ent["start"],
                end=ent["end"],
            )
            for ent in results
        ]
        return PredictResponse(tokens=tokens)
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
