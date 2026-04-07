# Text Ranking / Reranking

## Overview
Cross-encoder reranking for passage retrieval using ms-marco model.

## Technology Stack
- **Backend**: FastAPI + Python 3.11
- **Model**: cross-encoder/ms-marco-MiniLM-L-6-v2

## API Endpoints
- `GET /health` - Health check
- `POST /predict` - Rank passages by relevance to query

## Running with Docker
```bash
docker build -t adv-05 ./backend && docker run -p 8025:8000 adv-05
```
