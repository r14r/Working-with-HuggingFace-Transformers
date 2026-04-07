# 18 · Document Question Answering

## Overview
A FastAPI backend that extracts answers from document images (PDFs rendered as images, scanned forms, invoices, etc.) using LayoutLM fine-tuned for document QA. The model understands both the textual content and the 2-D layout of a document. Returns the extracted answer with a confidence score and token span positions.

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
| Model | `impira/layoutlm-document-qa` |
| Task | `document-question-answering` |
| Description | LayoutLM v2 fine-tuned on DocVQA and other document understanding benchmarks. Uses bounding-box position embeddings alongside text tokens so the model is layout-aware, making it ideal for structured documents like invoices, receipts, and forms. |

## API Endpoints

### `GET /health`
```json
{"status": "healthy", "app": "document-qa"}
```

### `POST /predict`
**Request**
```json
{
  "image_base64": "<base64-encoded-document-image>",
  "question": "What is the invoice number?"
}
```
**Response**
```json
{
  "answer": "INV-2024-001",
  "score": 0.993,
  "start": 5,
  "end": 6
}
```

## curl Examples
```bash
# From URL (public sample invoice)
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "image_url": "https://huggingface.co/spaces/impira/docquery/resolve/2359223c1837a7587402bda0f2643382a6eefeab/invoice.png",
    "question": "What is the invoice number?"
  }'

# From base64
IMAGE_B64=$(base64 -w 0 invoice.png)
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d "{\"image_base64\": \"$IMAGE_B64\", \"question\": \"What is the total amount due?\"}"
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
docker build -t document-qa .
docker run -p 8000:8000 -e MODEL_CACHE=/tmp/models document-qa
```
