# 12 · Language Detection

## Overview
A FastAPI backend that identifies the language of a given text using XLM-RoBERTa fine-tuned specifically for language identification. Supports 20 languages and returns confidence scores for all of them. A batch endpoint allows processing multiple texts in a single call.

## Technology Stack
| Layer | Technology |
|---|---|
| Framework | FastAPI 0.115 |
| Server | Uvicorn |
| ML | HuggingFace Transformers 4.46, PyTorch 2.4 |
| Language | Python 3.11 |
| Container | Docker (python:3.11-slim) |

## HuggingFace Model
| Field | Value |
|---|---|
| Model | `papluca/xlm-roberta-base-language-detection` |
| Task | `text-classification` |
| Description | XLM-RoBERTa base fine-tuned to detect 20 languages: Arabic, Bulgarian, German, Greek, English, Spanish, French, Hindi, Italian, Japanese, Dutch, Polish, Portuguese, Russian, Swahili, Thai, Turkish, Urdu, Vietnamese, and Chinese. |

## API Endpoints

### `GET /health`
```json
{"status": "healthy", "app": "language-detection"}
```

### `POST /predict`
**Request**
```json
{"text": "Bonjour, comment allez-vous?"}
```
**Response**
```json
{
  "language": "fr",
  "language_name": "French",
  "score": 0.9995,
  "all_scores": [
    {"language": "fr", "language_name": "French", "score": 0.9995},
    {"language": "en", "language_name": "English", "score": 0.0001}
  ]
}
```

### `POST /predict/batch`
**Request**
```json
{"texts": ["Hello world", "Hola mundo", "Bonjour le monde"]}
```
**Response**
```json
{"results": [...]}
```

## curl Examples
```bash
# Single prediction
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Guten Morgen, wie geht es Ihnen?"}'

# Batch prediction
curl -X POST http://localhost:8000/predict/batch \
  -H "Content-Type: application/json" \
  -d '{"texts": ["Hello!", "Ciao!", "こんにちは"]}'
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
docker build -t language-detection .
docker run -p 8000:8000 -e MODEL_CACHE=/tmp/models language-detection
```
