# 15 · Object Detection

## Overview
A FastAPI backend that detects and localises objects in images using Facebook's DETR (Detection Transformer) with a ResNet-50 backbone. Returns labels, confidence scores, and bounding box coordinates for every detected object above a configurable threshold.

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
| Model | `facebook/detr-resnet-50` |
| Task | `object-detection` |
| Description | DEtection TRansformer (DETR) trained end-to-end on COCO 2017. Uses a CNN backbone (ResNet-50) for feature extraction followed by a Transformer encoder-decoder that predicts bounding boxes and class labels in parallel. |

## API Endpoints

### `GET /health`
```json
{"status": "healthy", "app": "object-detection"}
```

### `POST /predict`
**Request**
```json
{
  "image_base64": "<base64-encoded-image>",
  "threshold": 0.9
}
```
**Response**
```json
{
  "detections": [
    {
      "label": "cat",
      "score": 0.983210,
      "box": {"xmin": 10, "ymin": 20, "xmax": 300, "ymax": 400}
    }
  ],
  "count": 1
}
```

## curl Examples
```bash
# From URL
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"image_url": "https://upload.wikimedia.org/wikipedia/commons/4/43/Cute_dog.jpg", "threshold": 0.8}'

# From base64 with lower threshold
IMAGE_B64=$(base64 -w 0 street.jpg)
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d "{\"image_base64\": \"$IMAGE_B64\", \"threshold\": 0.7}"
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
docker build -t object-detection .
docker run -p 8000:8000 -e MODEL_CACHE=/tmp/models object-detection
```
