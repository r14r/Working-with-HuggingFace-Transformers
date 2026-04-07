import os
from contextlib import asynccontextmanager
from typing import List, Dict, Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import pipeline

MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")
state = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    state["pipe"] = pipeline("zero-shot-classification", model="facebook/bart-large-mnli", cache_dir=MODEL_CACHE)
    yield
    state.clear()

app = FastAPI(title="Multi-Label Classification", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class PredictRequest(BaseModel):
    text: str
    labels: List[str]
    threshold: float = 0.5

class BatchRequest(BaseModel):
    texts: List[str]
    labels: List[str]
    threshold: float = 0.5

@app.get("/health")
def health():
    return {"status": "healthy", "app": "multi-label-classification"}

@app.post("/predict")
def predict(req: PredictRequest):
    result = state["pipe"](req.text, req.labels, multi_label=True)
    scores = dict(zip(result["labels"], result["scores"]))
    predicted = [l for l, s in scores.items() if s >= req.threshold]
    return {"text": req.text, "predicted_labels": predicted, "all_scores": scores}

@app.post("/predict/batch")
def predict_batch(req: BatchRequest):
    results = []
    for text in req.texts:
        result = state["pipe"](text, req.labels, multi_label=True)
        scores = dict(zip(result["labels"], result["scores"]))
        predicted = [l for l, s in scores.items() if s >= req.threshold]
        results.append({"text": text, "predicted_labels": predicted, "all_scores": scores})
    return {"results": results}

@app.get("/examples")
def examples():
    return {"examples": [
        {"text": "The movie has great visuals but weak plot", "labels": ["acting", "plot", "visuals", "soundtrack"]},
        {"text": "This laptop is fast but the battery life is poor", "labels": ["performance", "battery", "design", "price"]},
    ]}
