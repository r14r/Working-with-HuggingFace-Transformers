import os
import logging
from contextlib import asynccontextmanager
from typing import Any, Optional

import numpy as np
import torch
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import AutoModel, AutoTokenizer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/app/models")

state: dict[str, Any] = {}
document_store: list[dict] = []


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Loading model %s", MODEL_NAME)
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, cache_dir=MODEL_CACHE)
    model = AutoModel.from_pretrained(MODEL_NAME, cache_dir=MODEL_CACHE)
    model.eval()
    state["tokenizer"] = tokenizer
    state["model"] = model
    logger.info("Model loaded")
    yield
    state.clear()
    document_store.clear()


app = FastAPI(title="Semantic Search Engine", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- Schemas ----------

class DocumentIn(BaseModel):
    id: str
    text: str
    metadata: Optional[dict] = {}


class AddDocumentsRequest(BaseModel):
    documents: list[DocumentIn]


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


# ---------- Helpers ----------

def mean_pooling(model_output, attention_mask) -> np.ndarray:
    token_embeddings = model_output.last_hidden_state
    input_mask_expanded = (
        attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
    )
    pooled = torch.sum(token_embeddings * input_mask_expanded, dim=1) / torch.clamp(
        input_mask_expanded.sum(dim=1), min=1e-9
    )
    return pooled.detach().numpy()


def get_embedding(text: str) -> np.ndarray:
    tokenizer = state["tokenizer"]
    model = state["model"]
    encoded = tokenizer(text, padding=True, truncation=True, max_length=512, return_tensors="pt")
    with torch.no_grad():
        output = model(**encoded)
    embedding = mean_pooling(output, encoded["attention_mask"])[0]
    norm = np.linalg.norm(embedding)
    if norm > 0:
        embedding = embedding / norm
    return embedding


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))


# ---------- Endpoints ----------

@app.get("/health")
def health():
    return {"status": "healthy", "num_documents": len(document_store)}


@app.post("/documents/add")
def add_documents(request: AddDocumentsRequest):
    if not request.documents:
        raise HTTPException(status_code=400, detail="documents must not be empty")

    added = []
    for doc in request.documents:
        existing_ids = {d["id"] for d in document_store}
        if doc.id in existing_ids:
            for d in document_store:
                if d["id"] == doc.id:
                    d["text"] = doc.text
                    d["metadata"] = doc.metadata or {}
                    d["embedding"] = get_embedding(doc.text)
                    added.append(doc.id)
                    break
        else:
            embedding = get_embedding(doc.text)
            document_store.append(
                {"id": doc.id, "text": doc.text, "metadata": doc.metadata or {}, "embedding": embedding}
            )
            added.append(doc.id)

    return {"added": len(added), "ids": added, "total_documents": len(document_store)}


@app.post("/documents/search")
def search_documents(request: SearchRequest):
    if not document_store:
        return {"results": [], "query": request.query}
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="query must not be empty")

    query_embedding = get_embedding(request.query)
    scored = []
    for doc in document_store:
        score = cosine_similarity(query_embedding, doc["embedding"])
        scored.append({"id": doc["id"], "text": doc["text"], "metadata": doc["metadata"], "score": round(score, 6)})

    scored.sort(key=lambda x: x["score"], reverse=True)
    return {"results": scored[: request.top_k], "query": request.query}


@app.get("/documents/list")
def list_documents():
    docs = [{"id": d["id"], "text": d["text"], "metadata": d["metadata"]} for d in document_store]
    return {"documents": docs, "total": len(docs)}


@app.delete("/documents/{doc_id}")
def delete_document(doc_id: str):
    before = len(document_store)
    to_remove = [i for i, d in enumerate(document_store) if d["id"] == doc_id]
    if not to_remove:
        raise HTTPException(status_code=404, detail=f"Document '{doc_id}' not found")
    for i in reversed(to_remove):
        document_store.pop(i)
    return {"deleted": doc_id, "total_documents": len(document_store)}


@app.post("/documents/clear")
def clear_documents():
    count = len(document_store)
    document_store.clear()
    return {"cleared": count, "total_documents": 0}
