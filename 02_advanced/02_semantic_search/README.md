# Semantic Search Engine

## Overview
A FastAPI application implementing a semantic search engine using sentence transformers. Documents are stored in-memory with their embeddings, and cosine similarity is used to find the most relevant documents for a query.

## Technology Stack
- **Framework**: FastAPI
- **ML Library**: HuggingFace Transformers
- **Similarity**: NumPy cosine similarity
- **Embeddings**: Sentence Transformers (all-MiniLM-L6-v2)

## HuggingFace Model
| Field | Value |
|-------|-------|
| Model | `sentence-transformers/all-MiniLM-L6-v2` |
| Task | Feature Extraction (Sentence Embeddings) |
| Description | Lightweight sentence transformer producing 384-dim embeddings, optimized for semantic similarity |

## API Endpoints

### POST /documents/add
Add documents to the search index.
```bash
curl -X POST http://localhost:8000/documents/add \
  -H "Content-Type: application/json" \
  -d '{"documents": [{"id": "1", "text": "Machine learning is a subset of artificial intelligence.", "metadata": {"source": "wiki"}}, {"id": "2", "text": "Football is a popular sport played worldwide.", "metadata": {"source": "wiki"}}]}'
```

### POST /documents/search
Search for relevant documents.
```bash
curl -X POST http://localhost:8000/documents/search \
  -H "Content-Type: application/json" \
  -d '{"query": "what is machine learning?", "top_k": 3}'
```

### GET /documents/list
List all indexed documents.
```bash
curl http://localhost:8000/documents/list
```

### DELETE /documents/{doc_id}
Remove a document from the index.
```bash
curl -X DELETE http://localhost:8000/documents/doc123
```

### POST /documents/clear
Clear all documents.
```bash
curl -X POST http://localhost:8000/documents/clear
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
docker build -t semantic-search ./backend
docker run -p 8000:8000 -e MODEL_CACHE=/models -v $(pwd)/models:/models semantic-search
```
