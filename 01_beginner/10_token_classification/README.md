# 10 – Token Classification

## Overview

This app performs **fine-grained token classification** — labelling each word or span in a sentence with an entity type. Using a RoBERTa large model with `simple` aggregation, sub-word pieces are merged into complete entity spans. Ideal for information extraction, document processing, and knowledge graph construction.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Runtime | Python 3.11 |
| API Framework | FastAPI 0.115 |
| Server | Uvicorn |
| ML Framework | HuggingFace Transformers 4.46 + PyTorch 2.4 |
| Containerisation | Docker |

---

## HuggingFace Model

| Property | Value |
|---|---|
| **Model** | `Jean-Baptiste/roberta-large-ner-english` |
| **Task** | `token-classification` |
| **Description** | RoBERTa large fine-tuned on English NER data. Recognises four entity types — **PER** (person), **ORG** (organisation), **LOC** (location), **MISC** (miscellaneous). Delivers strong F1 scores particularly on technical and organisation names. |

---

## API Endpoints

### `GET /health`
```bash
curl http://localhost:8000/health
# {"status":"healthy","app":"token-classification"}
```

### `POST /predict`
Classify entity spans in the input text.

**Request body**
```json
{"text": "Hugging Face is based in New York City."}
```

**Response**
```json
{
  "tokens": [
    {"word": "Hugging Face", "label": "ORG", "score": 0.998234, "start": 0,  "end": 12},
    {"word": "New York City", "label": "LOC", "score": 0.997891, "start": 25, "end": 38}
  ]
}
```

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Hugging Face is based in New York City."}'
```

More examples:
```bash
# People and organisations
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Elon Musk founded SpaceX and Tesla in the United States."}'

# Locations and events
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "The 2024 Olympics were held in Paris, France."}'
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
docker build -t token-classification-api ./backend

docker run -p 8000:8000 \
  -e MODEL_CACHE=/models \
  -v $(pwd)/model-cache:/models \
  token-classification-api
```

> **Note**: `Jean-Baptiste/roberta-large-ner-english` is ~1.4 GB. Allow a few minutes for the first download.
