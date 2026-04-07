# 08 – Zero-Shot Classification

## Overview

This app classifies text into **any set of categories you define at inference time**, without any task-specific fine-tuning. Built on Natural Language Inference (NLI), it checks whether each candidate label entails the input text. Supports both single-label and multi-label modes.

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
| **Model** | `facebook/bart-large-mnli` |
| **Task** | `zero-shot-classification` |
| **Description** | BART large fine-tuned on the Multi-Genre Natural Language Inference (MNLI) corpus. Repurposed for zero-shot classification by framing each candidate label as a hypothesis. Achieves strong results across many classification tasks with no additional training. |

---

## API Endpoints

### `GET /health`
```bash
curl http://localhost:8000/health
# {"status":"healthy","app":"zero-shot-classification"}
```

### `POST /predict`
Classify text against a dynamic set of candidate labels.

**Request body**

| Field | Type | Default | Description |
|---|---|---|---|
| `text` | string | required | The text to classify |
| `candidate_labels` | list[string] | required | Labels to score the text against |
| `multi_label` | bool | `false` | `true` allows multiple labels to score highly |

```json
{
  "text": "Apple just announced a new iPhone",
  "candidate_labels": ["technology", "sports", "politics", "entertainment"],
  "multi_label": false
}
```

**Response**
```json
{
  "sequence": "Apple just announced a new iPhone",
  "labels": ["technology", "entertainment", "politics", "sports"],
  "scores": [0.981234, 0.010123, 0.005432, 0.003211]
}
```

```bash
# Single-label classification
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Apple just announced a new iPhone",
    "candidate_labels": ["technology", "sports", "politics", "entertainment"],
    "multi_label": false
  }'

# Multi-label classification
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "text": "The athlete won gold and signed a sponsorship deal with Nike",
    "candidate_labels": ["sports", "business", "health", "politics"],
    "multi_label": true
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
docker build -t zero-shot-api ./backend

docker run -p 8000:8000 \
  -e MODEL_CACHE=/models \
  -v $(pwd)/model-cache:/models \
  zero-shot-api
```

> **Note**: `facebook/bart-large-mnli` is ~1.6 GB. Allow a few minutes for the first download.
