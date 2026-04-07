# 16 · Image Segmentation

## Overview
A FastAPI backend that performs panoptic image segmentation using Facebook's DETR with a ResNet-50 panoptic head. Returns per-segment labels, confidence scores, and binary masks encoded as base64 PNG strings for easy transmission and rendering.

## Technology Stack
| Layer | Technology |
|---|---|
| Framework | FastAPI 0.115 |
| Server | Uvicorn |
| ML | HuggingFace Transformers 4.46, PyTorch 2.4 |
| Image Processing | Pillow 10.4, NumPy 1.26 |
| Language | Python 3.11 |
| Container | Docker (python:3.11-slim) |

## HuggingFace Model
| Field | Value |
|---|---|
| Model | `facebook/detr-resnet-50-panoptic` |
| Task | `image-segmentation` |
| Description | DETR extended with a panoptic segmentation head trained on COCO. Produces a mask for each detected segment (both "things" like cats and "stuff" like sky), enabling a complete scene understanding. |

## API Endpoints

### `GET /health`
```json
{"status": "healthy", "app": "image-segmentation"}
```

### `POST /predict`
**Request**
```json
{
  "image_base64": "<base64-encoded-image>"
}
```
**Response**
```json
{
  "segments": [
    {
      "label": "sky",
      "score": 0.97,
      "mask_base64": "<base64-encoded-PNG-mask>"
    },
    {
      "label": "cat",
      "score": 0.95,
      "mask_base64": "<base64-encoded-PNG-mask>"
    }
  ],
  "count": 2
}
```
Masks are grayscale PNGs (0 = background, 255 = segment) encoded as base64.

## curl Examples
```bash
# From URL
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"image_url": "https://upload.wikimedia.org/wikipedia/commons/4/43/Cute_dog.jpg"}'

# From base64
IMAGE_B64=$(base64 -w 0 scene.jpg)
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d "{\"image_base64\": \"$IMAGE_B64\"}"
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
docker build -t image-segmentation .
docker run -p 8000:8000 -e MODEL_CACHE=/tmp/models image-segmentation
```
