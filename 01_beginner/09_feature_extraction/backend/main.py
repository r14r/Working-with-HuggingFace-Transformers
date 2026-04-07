import os
import logging
from contextlib import asynccontextmanager
from typing import List

import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from transformers import pipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")
EMBEDDING_DIM = 384

extractor = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global extractor
    logger.info(f"Loading model: {MODEL_NAME}")
    extractor = pipeline(
        "feature-extraction",
        model=MODEL_NAME,
        cache_dir=MODEL_CACHE,
    )
    logger.info("Model loaded successfully")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Feature Extraction API",
    description="Sentence embeddings using all-MiniLM-L6-v2",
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


def mean_pooling(token_embeddings: np.ndarray) -> np.ndarray:
    """Mean pool token embeddings across the sequence dimension."""
    return token_embeddings.mean(axis=0)


def get_embedding(text: str) -> np.ndarray:
    """Extract and mean-pool embeddings for a single text."""
    # pipeline returns list[list[list[float]]] – shape: (1, seq_len, hidden_dim)
    raw = extractor(text)
    token_embeddings = np.array(raw[0])  # shape: (seq_len, hidden_dim)
    return mean_pooling(token_embeddings)  # shape: (hidden_dim,)


class PredictRequest(BaseModel):
    text: str = Field(..., example="This is a sentence.", min_length=1)


class PredictResponse(BaseModel):
    embedding: List[float]
    dimension: int


class SimilarityRequest(BaseModel):
    text1: str = Field(..., example="cat", min_length=1)
    text2: str = Field(..., example="dog", min_length=1)


class SimilarityResponse(BaseModel):
    cosine_similarity: float
    text1: str
    text2: str


@app.get("/health")
def health():
    return {"status": "healthy", "app": "feature-extraction"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if extractor is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    try:
        embedding = get_embedding(request.text)
        return PredictResponse(
            embedding=embedding.tolist(),
            dimension=len(embedding),
        )
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/predict/similarity", response_model=SimilarityResponse)
def predict_similarity(request: SimilarityRequest):
    if extractor is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    try:
        emb1 = get_embedding(request.text1)
        emb2 = get_embedding(request.text2)

        norm1 = np.linalg.norm(emb1)
        norm2 = np.linalg.norm(emb2)
        if norm1 == 0 or norm2 == 0:
            cosine_sim = 0.0
        else:
            cosine_sim = float(np.dot(emb1, emb2) / (norm1 * norm2))

        return SimilarityResponse(
            cosine_similarity=round(cosine_sim, 6),
            text1=request.text1,
            text2=request.text2,
        )
    except Exception as e:
        logger.error(f"Similarity error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
