# 01 – Sentiment Analysis

## Overview

This app classifies the emotional tone of a piece of text as **POSITIVE** or **NEGATIVE** with an associated confidence score. It exposes both a single-text endpoint and a batch endpoint so you can process multiple sentences in one request.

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
| **Model** | `distilbert-base-uncased-finetuned-sst-2-english` |
| **Task** | `sentiment-analysis` |
| **Description** | DistilBERT base uncased fine-tuned on the Stanford Sentiment Treebank v2 (SST-2) dataset. Achieves ~91 % accuracy on SST-2 at roughly half the size of BERT base. |

---

## API Endpoints

### `GET /health`
Returns service health status.

```bash
curl http://localhost:8000/health
# {"status":"healthy","app":"sentiment-analysis"}
```

### `POST /predict`
Classify the sentiment of a single text.

**Request body**
```json
{"text": "I love this product!"}
```

**Response**
```json
{"label": "POSITIVE", "score": 0.999847}
```

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "I love this product!"}'
```

### `POST /predict/batch`
Classify the sentiment of multiple texts in one call.

**Request body**
```json
{"texts": ["I love this!", "This is absolutely terrible."]}
```

**Response**
```json
{
  "results": [
    {"label": "POSITIVE", "score": 0.999812},
    {"label": "NEGATIVE", "score": 0.998764}
  ]
}
```

```bash
curl -X POST http://localhost:8000/predict/batch \
  -H "Content-Type: application/json" \
  -d '{"texts": ["I love this!", "This is absolutely terrible."]}'
```

---

## Running Locally

```bash
# Create a virtual environment
python -m venv .venv && source .venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt

# Start the server
cd backend
uvicorn main:app --reload --port 8000
```

The interactive API docs are available at <http://localhost:8000/docs>.

---

## Docker

```bash
# Build the image
docker build -t sentiment-analysis-api ./backend

# Run the container
docker run -p 8000:8000 \
  -e MODEL_CACHE=/models \
  -v $(pwd)/model-cache:/models \
  sentiment-analysis-api
```

The model is downloaded to `MODEL_CACHE` (default `/tmp/models`) on first startup. Mount a volume to persist it across container restarts.
