# 19 · Table Question Answering (TableQA)

## Overview
A FastAPI backend that answers natural-language questions over structured tabular data using Google's TAPAS fine-tuned on WikiTableQuestions. The model reasons over rows and columns to apply aggregation operations (SUM, AVERAGE, COUNT, etc.) or select individual cells to produce the answer.

## Technology Stack
| Layer | Technology |
|---|---|
| Framework | FastAPI 0.115 |
| Server | Uvicorn |
| ML | HuggingFace Transformers 4.46, PyTorch 2.4 |
| Data | pandas 2.2 |
| Language | Python 3.11 |
| Container | Docker (python:3.11-slim) |

## HuggingFace Model
| Field | Value |
|---|---|
| Model | `google/tapas-base-finetuned-wtq` |
| Task | `table-question-answering` |
| Description | TAPAS (Table Parser) extends BERT with additional positional embeddings for row/column indices. Fine-tuned on WikiTableQuestions (WTQ), a benchmark requiring multi-step reasoning over Wikipedia tables. |

## API Endpoints

### `GET /health`
```json
{"status": "healthy", "app": "table-qa"}
```

### `POST /predict`
The table is a dict where each key is a column name and each value is a list of strings (all columns must have the same length).

**Request**
```json
{
  "table": {
    "Name": ["Alice", "Bob", "Charlie"],
    "Age": ["30", "25", "35"],
    "Salary": ["50000", "45000", "60000"]
  },
  "query": "What is the average salary?"
}
```
**Response**
```json
{
  "answer": "51666.666",
  "aggregator": "AVERAGE",
  "cells": ["50000", "45000", "60000"],
  "coordinates": [[0, 2], [1, 2], [2, 2]]
}
```

## curl Examples
```bash
# Average salary
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "table": {
      "Name": ["Alice", "Bob", "Charlie"],
      "Age": ["30", "25", "35"],
      "Salary": ["50000", "45000", "60000"]
    },
    "query": "What is the average salary?"
  }'

# Who has the highest salary?
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "table": {
      "Name": ["Alice", "Bob", "Charlie"],
      "Department": ["Engineering", "Marketing", "Engineering"],
      "Salary": ["90000", "70000", "95000"]
    },
    "query": "Who has the highest salary?"
  }'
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
docker build -t table-qa .
docker run -p 8000:8000 -e MODEL_CACHE=/tmp/models table-qa
```
