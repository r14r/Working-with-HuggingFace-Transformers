# 11 · Text-to-Text Generation (T5)

## Overview
A FastAPI backend that performs text-to-text generation using Google's T5-small model. T5 is a unified transformer model that frames every NLP task as "text-in, text-out", supporting translation, summarisation, and question answering through simple task prefixes.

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
| Model | `t5-small` |
| Task | `text2text-generation` |
| Description | Compact (~60M params) seq2seq model pre-trained on the Colossal Clean Crawled Corpus (C4). Supports translation, summarisation, and QA via task prefix strings. |

## API Endpoints

### `GET /health`
```json
{"status": "healthy", "app": "text2text-generation"}
```

### `GET /examples`
Returns example prompts for every supported task.

### `POST /predict`
**Request**
```json
{
  "text": "translate English to German: Hello, how are you?",
  "max_length": 128
}
```
**Response**
```json
{"generated_text": "Hallo, wie geht es Ihnen?", "input_text": "translate English to German: Hello, how are you?"}
```

#### Supported task prefixes
| Prefix | Example |
|---|---|
| `translate English to German:` | `translate English to German: Good morning` |
| `translate English to French:` | `translate English to French: Good morning` |
| `translate English to Romanian:` | `translate English to Romanian: Good morning` |
| `summarize:` | `summarize: <long text>` |
| `question: … context:` | `question: What is AI? context: AI is the simulation of intelligence in machines.` |

## curl Examples
```bash
# Health check
curl http://localhost:8000/health

# Translation
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "translate English to French: I love machine learning.", "max_length": 64}'

# Summarisation
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "summarize: Artificial intelligence is the simulation of human intelligence processes by machines, especially computer systems.", "max_length": 64}'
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
docker build -t t5-text2text .
docker run -p 8000:8000 -e MODEL_CACHE=/tmp/models t5-text2text
```
