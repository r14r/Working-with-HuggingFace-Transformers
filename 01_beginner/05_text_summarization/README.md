# 05 – Text Summarization

## Overview

This app produces **abstractive summaries** of long-form text using BART. Unlike extractive methods that select sentences verbatim, BART generates new sentences that capture the most important information. It works well on news articles, research abstracts, and documentation.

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
| **Model** | `facebook/bart-large-cnn` |
| **Task** | `summarization` |
| **Description** | BART large fine-tuned on the CNN/DailyMail dataset. State-of-the-art abstractive summarisation model that generates human-readable summaries. Achieves strong ROUGE scores on news summarisation benchmarks. |

---

## API Endpoints

### `GET /health`
```bash
curl http://localhost:8000/health
# {"status":"healthy","app":"text-summarization"}
```

### `POST /predict`
Summarise a long piece of text.

**Request body**

| Field | Type | Default | Description |
|---|---|---|---|
| `text` | string | required | Article / document to summarise (min 50 chars) |
| `max_length` | int | `150` | Maximum summary length in tokens (10–1024) |
| `min_length` | int | `30` | Minimum summary length in tokens (5–512) |

```json
{
  "text": "NASA's James Webb Space Telescope has captured unprecedented images of the early universe...",
  "max_length": 100,
  "min_length": 30
}
```

**Response**
```json
{"summary": "NASA's Webb Telescope has captured new images of the early universe."}
```

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "text": "NASA'\''s James Webb Space Telescope has captured unprecedented images of the early universe, revealing galaxies that formed just hundreds of millions of years after the Big Bang. The images show structures never seen before and are helping astronomers refine theories of cosmic evolution.",
    "max_length": 80,
    "min_length": 20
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
docker build -t summarization-api ./backend

docker run -p 8000:8000 \
  -e MODEL_CACHE=/models \
  -v $(pwd)/model-cache:/models \
  summarization-api
```

> **Note**: `facebook/bart-large-cnn` is ~1.6 GB. Allow a few minutes for the first download.
