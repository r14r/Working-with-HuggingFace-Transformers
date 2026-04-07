# 17 · Visual Question Answering

## Overview
A FastAPI backend that answers natural-language questions about images using ViLT (Vision-and-Language Transformer) fine-tuned on VQA v2. The model jointly processes image pixels and question tokens without relying on a separate object-detection backbone. Returns the top-k candidate answers with confidence scores.

## Technology Stack
| Layer | Technology |
|---|---|
| Framework | FastAPI 0.115 |
| Server | Uvicorn |
| ML | HuggingFace Transformers 4.46, PyTorch 2.4 |
| Image Processing | Pillow 10.4 |
| Language | Python 3.11 |
| Container | Docker (python:3.11-slim) |

## HuggingFace Model
| Field | Value |
|---|---|
| Model | `dandelin/vilt-b32-finetuned-vqa` |
| Task | `visual-question-answering` |
| Description | ViLT-B/32 fine-tuned on VQA v2 (~3472 candidate answer labels). A lightweight multimodal model that encodes image patches and text tokens in a single stream using a standard Transformer. |

## API Endpoints

### `GET /health`
```json
{"status": "healthy", "app": "visual-question-answering"}
```

### `POST /predict`
**Request**
```json
{
  "image_base64": "<base64-encoded-image>",
  "question": "What color is the sky?",
  "top_k": 3
}
```
**Response**
```json
{
  "answers": [
    {"answer": "blue", "score": 0.983},
    {"answer": "light blue", "score": 0.012},
    {"answer": "gray", "score": 0.003}
  ],
  "question": "What color is the sky?"
}
```

## curl Examples
```bash
# From URL
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "image_url": "https://upload.wikimedia.org/wikipedia/commons/4/43/Cute_dog.jpg",
    "question": "What animal is in the picture?",
    "top_k": 3
  }'

# From base64
IMAGE_B64=$(base64 -w 0 photo.jpg)
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d "{\"image_base64\": \"$IMAGE_B64\", \"question\": \"How many people are there?\", \"top_k\": 3}"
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
docker build -t visual-qa .
docker run -p 8000:8000 -e MODEL_CACHE=/tmp/models visual-qa
```
