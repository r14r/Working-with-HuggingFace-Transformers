# Custom NER Training Pipeline

## Overview
A FastAPI application that demonstrates custom Named Entity Recognition (NER) training using HuggingFace Transformers. It provides inference with a pretrained BERT-based NER model, dataset preparation in BIO format, training configuration, and a fine-tuning simulation endpoint using the Trainer API.

## Technology Stack
- **Framework**: FastAPI
- **ML Library**: HuggingFace Transformers, PyTorch
- **Training**: HuggingFace Trainer API
- **Evaluation**: seqeval
- **Tokenization**: BERT WordPiece tokenizer

## HuggingFace Model
| Field | Value |
|-------|-------|
| Model | `dslim/bert-base-NER` |
| Task | Token Classification (NER) |
| Description | BERT-base fine-tuned on CoNLL-2003 NER dataset, recognizing PER, ORG, LOC, MISC entities |

## API Endpoints

### POST /predict
Run NER inference on text.
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Apple Inc. was founded by Steve Jobs in Cupertino."}'
```

### POST /dataset/prepare
Convert annotated sentences to BIO format.
```bash
curl -X POST http://localhost:8000/dataset/prepare \
  -H "Content-Type: application/json" \
  -d '{"sentences": [{"tokens": ["Barack", "Obama", "was", "born"], "labels": ["B-PER", "I-PER", "O", "O"]}]}'
```

### POST /train/config
Get a TrainingArguments configuration.
```bash
curl -X POST http://localhost:8000/train/config \
  -H "Content-Type: application/json" \
  -d '{"num_train_epochs": 3, "per_device_train_batch_size": 8, "output_dir": "./ner_model"}'
```

### POST /train/start
Run a fine-tuning simulation (tokenization + a few training steps).
```bash
curl -X POST http://localhost:8000/train/start \
  -H "Content-Type: application/json" \
  -d '{"sentences": [{"tokens": ["Barack", "Obama", "visited", "Paris"], "labels": ["B-PER", "I-PER", "O", "B-LOC"]}], "num_steps": 2}'
```

### GET /health
```bash
curl http://localhost:8000/health
```

## Running Locally
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

## Docker
```bash
docker build -t ner-training-pipeline ./backend
docker run -p 8000:8000 -e MODEL_CACHE=/models -v $(pwd)/models:/models ner-training-pipeline
```
