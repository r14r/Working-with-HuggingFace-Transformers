# 03 – Question Answering

## Overview

This app performs **extractive question answering**: given a question and a context paragraph, it locates and returns the span of text within the context that best answers the question. It is ideal for document comprehension, FAQ bots, and information extraction tasks.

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
| **Model** | `distilbert-base-cased-distilled-squad` |
| **Task** | `question-answering` |
| **Description** | DistilBERT base cased distilled and fine-tuned on SQuAD v1.1. Retains ~97 % of BERT's performance at 60 % of the size and 60 % faster inference. |

---

## API Endpoints

### `GET /health`
```bash
curl http://localhost:8000/health
# {"status":"healthy","app":"question-answering"}
```

### `POST /predict`
Answer a question from a given context.

**Request body**
```json
{
  "question": "Where was Barack Obama born?",
  "context": "Barack Obama was born in Hawaii in 1961."
}
```

**Response**
```json
{"answer": "Hawaii", "score": 0.998123, "start": 25, "end": 31}
```

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Where was Barack Obama born?",
    "context": "Barack Obama was born in Hawaii in 1961."
  }'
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
docker build -t qa-api ./backend

docker run -p 8000:8000 \
  -e MODEL_CACHE=/models \
  -v $(pwd)/model-cache:/models \
  qa-api
```
