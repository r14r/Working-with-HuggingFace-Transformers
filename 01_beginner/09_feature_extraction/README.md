# 09 – Feature Extraction (Embeddings)

## Overview

This app converts text into dense vector **embeddings** (numerical representations) that capture semantic meaning. Sentences with similar meanings will have embeddings that are close together in vector space. The app also provides a **cosine similarity** endpoint to directly compare two pieces of text. Useful for semantic search, clustering, and recommendation systems.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Runtime | Python 3.11 |
| API Framework | FastAPI 0.115 |
| Server | Uvicorn |
| ML Framework | HuggingFace Transformers 4.46 + PyTorch 2.4 |
| Numerics | NumPy 1.26 |
| Containerisation | Docker |

---

## HuggingFace Model

| Property | Value |
|---|---|
| **Model** | `sentence-transformers/all-MiniLM-L6-v2` |
| **Task** | `feature-extraction` |
| **Description** | A lightweight sentence-transformer (22 M parameters) distilled from larger models. Produces 384-dimensional embeddings optimised for semantic similarity tasks. Achieves excellent performance on the SBERT benchmarks at high speed. |

---

## API Endpoints

### `GET /health`
```bash
curl http://localhost:8000/health
# {"status":"healthy","app":"feature-extraction"}
```

### `POST /predict`
Generate a 384-dimensional embedding for a text.

**Request body**
```json
{"text": "This is a sentence."}
```

**Response**
```json
{
  "embedding": [0.0521, -0.1432, 0.0891, "..."],
  "dimension": 384
}
```

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "This is a sentence."}'
```

### `POST /predict/similarity`
Compute the cosine similarity between two texts. Returns a value between -1 (opposite) and 1 (identical meaning).

**Request body**
```json
{"text1": "cat", "text2": "dog"}
```

**Response**
```json
{
  "cosine_similarity": 0.873412,
  "text1": "cat",
  "text2": "dog"
}
```

```bash
curl -X POST http://localhost:8000/predict/similarity \
  -H "Content-Type: application/json" \
  -d '{"text1": "The cat sat on the mat", "text2": "A feline rested on a rug"}'
```

---

## Running Locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
cd backend
uvicorn main:app --reload --port 8000
```

Interactive docs: <http://localhost:8000/docs>

---

## Docker

```bash
docker build -t feature-extraction-api ./backend

docker run -p 8000:8000 \
  -e MODEL_CACHE=/models \
  -v $(pwd)/model-cache:/models \
  feature-extraction-api
```
