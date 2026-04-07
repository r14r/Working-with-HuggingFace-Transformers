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

MODEL_NAME = "dbmdz/bert-large-cased-finetuned-conll03-english"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")

ner_pipeline = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global ner_pipeline
    logger.info(f"Loading model: {MODEL_NAME}")
    ner_pipeline = pipeline(
        "ner",
        model=MODEL_NAME,
        aggregation_strategy="simple",
        cache_dir=MODEL_CACHE,
    )
    logger.info("Model loaded successfully")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Named Entity Recognition API",
    description="NER using BERT large fine-tuned on CoNLL-2003",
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
    text: str = Field(..., example="Barack Obama was born in Hawaii", min_length=1)


class Entity(BaseModel):
    word: str
    entity_group: str
    score: float
    start: int
    end: int


class PredictResponse(BaseModel):
    entities: List[Entity]


@app.get("/health")
def health():
    return {"status": "healthy", "app": "named-entity-recognition"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if ner_pipeline is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    try:
        results = ner_pipeline(request.text)
        entities = [
            Entity(
                word=ent["word"],
                entity_group=ent["entity_group"],
                score=round(float(ent["score"]), 6),
                start=ent["start"],
                end=ent["end"],
            )
            for ent in results
        ]
        return PredictResponse(entities=entities)
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
