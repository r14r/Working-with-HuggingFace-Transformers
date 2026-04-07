# Multi-Label Classification

## Overview
Classifies text into multiple categories simultaneously using zero-shot learning.

## Technology Stack
- **Backend**: FastAPI + Python 3.11
- **ML Framework**: HuggingFace Transformers
- **Model**: facebook/bart-large-mnli

## API Endpoints
- `GET /health` - Health check
- `POST /predict` - Multi-label classify a text
- `POST /predict/batch` - Batch classification
- `GET /examples` - Example inputs

## Running with Docker
```bash
docker build -t adv-04 ./backend && docker run -p 8024:8000 adv-04
```
