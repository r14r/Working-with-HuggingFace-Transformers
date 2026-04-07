# 06 – Translation

## Overview

This app translates text between languages using Helsinki-NLP's Opus-MT models. It supports four English-to-X language pairs out of the box and caches each model after first load so subsequent requests to the same pair are served instantly.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Runtime | Python 3.11 |
| API Framework | FastAPI 0.115 |
| Server | Uvicorn |
| ML Framework | HuggingFace Transformers 4.46 + PyTorch 2.4 |
| Tokeniser extras | sentencepiece, sacremoses |
| Containerisation | Docker |

---

## HuggingFace Models

| Language Pair | Model |
|---|---|
| English → French (`en-fr`) | `Helsinki-NLP/opus-mt-en-fr` |
| English → German (`en-de`) | `Helsinki-NLP/opus-mt-en-de` |
| English → Spanish (`en-es`) | `Helsinki-NLP/opus-mt-en-es` |
| English → Chinese (`en-zh`) | `Helsinki-NLP/opus-mt-en-zh` |

All models are part of the Helsinki-NLP Opus-MT family — lightweight Transformer-based NMT models trained on the OPUS corpus.

---

## API Endpoints

### `GET /health`
```bash
curl http://localhost:8000/health
# {"status":"healthy","app":"translation"}
```

### `GET /supported-pairs`
List all supported language pairs and their models.

```bash
curl http://localhost:8000/supported-pairs
```

### `POST /predict`
Translate text from a source language to a target language.

**Request body**

| Field | Type | Default | Description |
|---|---|---|---|
| `text` | string | required | Text to translate |
| `source_lang` | string | `"en"` | Source language code |
| `target_lang` | string | `"fr"` | Target language code |

```json
{
  "text": "Hello, how are you?",
  "source_lang": "en",
  "target_lang": "fr"
}
```

**Response**
```json
{
  "translated_text": "Bonjour, comment allez-vous?",
  "source_lang": "en",
  "target_lang": "fr",
  "model_used": "Helsinki-NLP/opus-mt-en-fr"
}
```

```bash
# English → French
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, how are you?", "source_lang": "en", "target_lang": "fr"}'

# English → German
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "The weather is beautiful today.", "source_lang": "en", "target_lang": "de"}'

# English → Spanish
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Where is the nearest hospital?", "source_lang": "en", "target_lang": "es"}'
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
docker build -t translation-api ./backend

docker run -p 8000:8000 \
  -e MODEL_CACHE=/models \
  -v $(pwd)/model-cache:/models \
  translation-api
```
