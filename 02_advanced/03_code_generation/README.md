# Code Generation API

## Overview
A FastAPI application for AI-powered code generation using Salesforce CodeGen. It supports generating code from natural language prompts and completing partial code snippets across multiple programming languages.

## Technology Stack
- **Framework**: FastAPI
- **ML Library**: HuggingFace Transformers
- **Model Architecture**: CodeGen (autoregressive transformer for code)
- **Inference**: Pipeline API with text-generation

## HuggingFace Model
| Field | Value |
|-------|-------|
| Model | `Salesforce/codegen-350M-mono` |
| Task | Text Generation (Code) |
| Description | 350M parameter CodeGen model trained on Python code from The Pile dataset |

## API Endpoints

### POST /predict
Generate code from a prompt.
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"prompt": "def fibonacci(n):", "language": "python", "max_new_tokens": 200, "temperature": 0.2}'
```

### POST /predict/complete
Complete a partial code snippet.
```bash
curl -X POST http://localhost:8000/predict/complete \
  -H "Content-Type: application/json" \
  -d '{"code": "def sort_list(arr):\n    # Sort using bubble sort\n", "max_new_tokens": 150}'
```

### GET /examples
Get example prompts for different languages.
```bash
curl http://localhost:8000/examples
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
docker build -t code-generation ./backend
docker run -p 8000:8000 -e MODEL_CACHE=/models -v $(pwd)/models:/models code-generation
```
