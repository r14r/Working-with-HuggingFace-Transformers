# 07 – Fill Mask

## Overview

This app predicts the most likely words to replace a `[MASK]` token in a sentence using BERT's masked language modelling (MLM) head. It returns the top-k candidate tokens ranked by probability. Useful for exploring language model behaviour, data augmentation, and vocabulary analysis.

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
| **Model** | `bert-base-uncased` |
| **Task** | `fill-mask` |
| **Description** | The original BERT base model (uncased, 110 M parameters) pre-trained on BooksCorpus and English Wikipedia using masked language modelling and next-sentence prediction objectives. |

---

## API Endpoints

### `GET /health`
```bash
curl http://localhost:8000/health
# {"status":"healthy","app":"fill-mask"}
```

### `POST /predict`
Predict the top-k tokens for a `[MASK]` in the input text.

**Request body**

| Field | Type | Default | Description |
|---|---|---|---|
| `text` | string | required | Sentence containing exactly one `[MASK]` token |
| `top_k` | int | `5` | Number of predictions to return (1–20) |

```json
{
  "text": "Paris is the [MASK] of France.",
  "top_k": 5
}
```

**Response**
```json
{
  "predictions": [
    {"token_str": "capital", "score": 0.997981, "sequence": "paris is the capital of france."},
    {"token_str": "city",    "score": 0.000983, "sequence": "paris is the city of france."},
    {"token_str": "centre",  "score": 0.000412, "sequence": "paris is the centre of france."},
    {"token_str": "heart",   "score": 0.000281, "sequence": "paris is the heart of france."},
    {"token_str": "hub",     "score": 0.000109, "sequence": "paris is the hub of france."}
  ]
}
```

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Paris is the [MASK] of France.", "top_k": 5}'
```

> **Note**: The input text must contain exactly one `[MASK]` token. Requests without it will receive a 422 validation error.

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
docker build -t fill-mask-api ./backend

docker run -p 8000:8000 \
  -e MODEL_CACHE=/models \
  -v $(pwd)/model-cache:/models \
  fill-mask-api
```
