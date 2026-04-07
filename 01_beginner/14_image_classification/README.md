# 14 · Image Classification

## Overview
A FastAPI backend that classifies images using Google's Vision Transformer (ViT) pretrained on ImageNet-21k and fine-tuned on ImageNet-1k. Accepts images as base64-encoded JSON, a remote URL, or multipart file upload. Returns top-k predictions with confidence scores.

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
| Model | `google/vit-base-patch16-224` |
| Task | `image-classification` |
| Description | Vision Transformer (ViT) with 86M parameters that splits images into 16×16 patches and processes them with a standard Transformer encoder. Fine-tuned on ImageNet-1k (1000 classes). |

## API Endpoints

### `GET /health`
```json
{"status": "healthy", "app": "image-classification"}
```

### `POST /predict`
Accepts `image_base64` or `image_url`.

**Request (base64)**
```json
{
  "image_base64": "<base64-encoded-image>",
  "top_k": 5
}
```
**Request (URL)**
```json
{
  "image_url": "https://upload.wikimedia.org/wikipedia/commons/4/43/Cute_dog.jpg",
  "top_k": 3
}
```
**Response**
```json
{
  "predictions": [
    {"label": "tabby, tabby cat", "score": 0.952341},
    {"label": "tiger cat", "score": 0.023456}
  ]
}
```

### `POST /predict/upload`
Multipart file upload.

```bash
curl -X POST http://localhost:8000/predict/upload \
  -F "file=@cat.jpg" \
  -F "top_k=5"
```

## curl Examples
```bash
# From URL
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"image_url": "https://upload.wikimedia.org/wikipedia/commons/4/43/Cute_dog.jpg", "top_k": 3}'

# From base64
IMAGE_B64=$(base64 -w 0 cat.jpg)
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d "{\"image_base64\": \"$IMAGE_B64\", \"top_k\": 5}"

# File upload
curl -X POST http://localhost:8000/predict/upload -F "file=@cat.jpg"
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
docker build -t image-classification .
docker run -p 8000:8000 -e MODEL_CACHE=/tmp/models image-classification
```
