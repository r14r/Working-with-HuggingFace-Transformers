# 02 – Named Entity Recognition (NER)

## Overview

This app identifies and classifies named entities in text into categories such as **PER** (person), **ORG** (organisation), **LOC** (location), and **MISC** (miscellaneous). Entity spans are merged using the `simple` aggregation strategy so sub-word tokens are combined into whole words.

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
| **Model** | `dbmdz/bert-large-cased-finetuned-conll03-english` |
| **Task** | `ner` (token classification) |
| **Description** | BERT large cased fine-tuned on the CoNLL-2003 English NER dataset. Recognises four entity types: PER, ORG, LOC, MISC. Achieves ~92 % F1 on the CoNLL-2003 test set. |

---

## API Endpoints

### `GET /health`
```bash
curl http://localhost:8000/health
# {"status":"healthy","app":"named-entity-recognition"}
```

### `POST /predict`
Extract named entities from text.

**Request body**
```json
{"text": "Barack Obama was born in Hawaii"}
```

**Response**
```json
{
  "entities": [
    {"word": "Barack Obama", "entity_group": "PER", "score": 0.999423, "start": 0, "end": 12},
    {"word": "Hawaii", "entity_group": "LOC", "score": 0.998701, "start": 25, "end": 31}
  ]
}
```

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Barack Obama was born in Hawaii"}'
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
docker build -t ner-api ./backend

docker run -p 8000:8000 \
  -e MODEL_CACHE=/models \
  -v $(pwd)/model-cache:/models \
  ner-api
```
