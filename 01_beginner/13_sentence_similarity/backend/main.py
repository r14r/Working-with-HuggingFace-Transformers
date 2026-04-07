import os
import logging
from contextlib import asynccontextmanager
from typing import List

import numpy as np
import torch
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from transformers import AutoModel, AutoTokenizer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")

tokenizer = None
model = None


def mean_pooling(model_output, attention_mask):
    token_embeddings = model_output.last_hidden_state
    input_mask_expanded = (
        attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
    )
    return torch.sum(token_embeddings * input_mask_expanded, 1) / torch.clamp(
        input_mask_expanded.sum(1), min=1e-9
    )


def get_embeddings(texts: List[str]) -> np.ndarray:
    encoded = tokenizer(
        texts,
        padding=True,
        truncation=True,
        max_length=512,
        return_tensors="pt",
    )
    with torch.no_grad():
        output = model(**encoded)
    embeddings = mean_pooling(output, encoded["attention_mask"])
    # L2 normalise
    norms = embeddings.norm(dim=1, keepdim=True).clamp(min=1e-9)
    return (embeddings / norms).numpy()


@asynccontextmanager
async def lifespan(app: FastAPI):
    global tokenizer, model
    logger.info(f"Loading model: {MODEL_NAME}")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, cache_dir=MODEL_CACHE)
    model = AutoModel.from_pretrained(MODEL_NAME, cache_dir=MODEL_CACHE)
    model.eval()
    logger.info("Model loaded successfully")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Sentence Similarity API",
    description="Sentence similarity using all-MiniLM-L6-v2 with mean pooling",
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
    sentence1: str = Field(..., example="A cat is sleeping")
    sentence2: str = Field(..., example="A kitten is napping")


class PredictResponse(BaseModel):
    cosine_similarity: float
    euclidean_distance: float


class RankRequest(BaseModel):
    query: str = Field(..., example="machine learning")
    sentences: List[str] = Field(
        ..., example=["deep learning", "cooking", "neural networks", "football"]
    )


class RankedSentence(BaseModel):
    sentence: str
    score: float
    rank: int


class RankResponse(BaseModel):
    ranked: List[RankedSentence]


@app.get("/health")
def health():
    return {"status": "healthy", "app": "sentence-similarity"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    try:
        embeddings = get_embeddings([request.sentence1, request.sentence2])
        e1, e2 = embeddings[0], embeddings[1]
        cosine_sim = float(np.dot(e1, e2))
        euclidean_dist = float(np.linalg.norm(e1 - e2))
        return PredictResponse(
            cosine_similarity=round(cosine_sim, 6),
            euclidean_distance=round(euclidean_dist, 6),
        )
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/predict/rank", response_model=RankResponse)
def predict_rank(request: RankRequest):
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    if not request.sentences:
        raise HTTPException(status_code=422, detail="sentences list cannot be empty")
    try:
        all_texts = [request.query] + request.sentences
        embeddings = get_embeddings(all_texts)
        query_emb = embeddings[0]
        sentence_embs = embeddings[1:]

        scores = [float(np.dot(query_emb, se)) for se in sentence_embs]
        ranked_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)

        ranked = [
            RankedSentence(
                sentence=request.sentences[i],
                score=round(scores[i], 6),
                rank=rank + 1,
            )
            for rank, i in enumerate(ranked_indices)
        ]
        return RankResponse(ranked=ranked)
    except Exception as e:
        logger.error(f"Rank prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
