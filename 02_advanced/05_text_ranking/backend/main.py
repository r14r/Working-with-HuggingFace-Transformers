import os
from contextlib import asynccontextmanager
from typing import List
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")
MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"
state = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    state["tokenizer"] = AutoTokenizer.from_pretrained(MODEL_NAME, cache_dir=MODEL_CACHE)
    state["model"] = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME, cache_dir=MODEL_CACHE)
    state["model"].eval()
    yield
    state.clear()

app = FastAPI(title="Text Ranking", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class RankRequest(BaseModel):
    query: str
    passages: List[str]
    top_k: int = 5

@app.get("/health")
def health():
    return {"status": "healthy", "app": "text-ranking"}

@app.post("/predict")
def predict(req: RankRequest):
    pairs = [[req.query, p] for p in req.passages]
    inputs = state["tokenizer"](pairs, padding=True, truncation=True, max_length=512, return_tensors="pt")
    with torch.no_grad():
        scores = state["model"](**inputs).logits.squeeze(-1).tolist()
    if isinstance(scores, float):
        scores = [scores]
    ranked = sorted(zip(req.passages, scores), key=lambda x: x[1], reverse=True)
    top = ranked[:req.top_k]
    return {"ranked_passages": [{"passage": p, "score": round(s, 4), "rank": i+1} for i,(p,s) in enumerate(top)]}
