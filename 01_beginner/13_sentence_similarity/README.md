# 13 · Sentence Similarity

## Overview
A FastAPI backend that computes semantic similarity between sentences using the `all-MiniLM-L6-v2` sentence-transformer. Instead of using the high-level pipeline, this app uses `AutoTokenizer` and `AutoModel` directly with a custom **mean pooling** implementation, giving finer control over the embedding process. A ranking endpoint orders a list of candidate sentences by similarity to a query.

## Technology Stack
| Layer | Technology |
|---|---|
| Framework | FastAPI 0.115 |
| Server | Uvicorn |
| ML | HuggingFace Transformers 4.46, PyTorch 2.4, NumPy 1.26 |
| Language | Python 3.11 |
| Container | Docker (python:3.11-slim) |

## HuggingFace Model
| Field | Value |
|---|---|
| Model | `sentence-transformers/all-MiniLM-L6-v2` |
| Task | Sentence Embeddings (no standard pipeline — manual tokenize + mean-pool + L2-normalise) |
| Description | A compact 22M-parameter model that maps sentences to a 384-dimensional dense vector space. Trained with a contrastive objective for semantic textual similarity tasks. |

## API Endpoints

### `GET /health`
```json
{"status": "healthy", "app": "sentence-similarity"}
```

### `POST /predict`
Computes cosine similarity and Euclidean distance between two sentences.

**Request**
```json
{
  "sentence1": "A cat is sleeping",
  "sentence2": "A kitten is napping"
}
```
**Response**
```json
{
  "cosine_similarity": 0.891234,
  "euclidean_distance": 0.453210
}
```

### `POST /predict/rank`
Ranks a list of sentences by similarity to a query.

**Request**
```json
{
  "query": "machine learning",
  "sentences": ["deep learning", "cooking", "neural networks", "football"]
}
```
**Response**
```json
{
  "ranked": [
    {"sentence": "deep learning", "score": 0.912, "rank": 1},
    {"sentence": "neural networks", "score": 0.887, "rank": 2},
    {"sentence": "cooking", "score": 0.112, "rank": 3},
    {"sentence": "football", "score": 0.098, "rank": 4}
  ]
}
```

## curl Examples
```bash
# Pairwise similarity
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"sentence1": "I enjoy coding", "sentence2": "Programming is my hobby"}'

# Rank sentences
curl -X POST http://localhost:8000/predict/rank \
  -H "Content-Type: application/json" \
  -d '{"query": "climate change", "sentences": ["global warming", "pizza recipes", "renewable energy", "soccer"]}'
```

## Running Locally
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```
Interactive docs: http://localhost:8000/docs

## Docker
```bash
cd backend
docker build -t sentence-similarity .
docker run -p 8000:8000 -e MODEL_CACHE=/tmp/models sentence-similarity
```
