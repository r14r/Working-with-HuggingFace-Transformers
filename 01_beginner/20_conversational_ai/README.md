# 20 · Conversational AI

## Overview
A FastAPI backend that powers a multi-turn conversational chatbot using Microsoft's DialoGPT-medium. Conversation history is maintained per `session_id` in memory, enabling coherent multi-turn dialogues. Sessions can be listed and reset independently.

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
| Model | `microsoft/DialoGPT-medium` |
| Task | `conversational` |
| Description | DialoGPT-medium (345M parameters) is a GPT-2 variant fine-tuned on 147M Reddit conversation threads. Produces open-domain conversational responses. Conversation context is maintained through multi-turn history. |

## API Endpoints

### `GET /health`
```json
{"status": "healthy", "app": "conversational-ai"}
```

### `GET /sessions`
Lists all active sessions and their turn counts.
```json
{
  "sessions": [
    {"session_id": "user123", "turns": 3}
  ],
  "total": 1
}
```

### `POST /predict`
Send a message and receive a reply. Conversation context is preserved across calls with the same `session_id`.

**Request**
```json
{
  "message": "Hello, how are you?",
  "session_id": "user123",
  "max_new_tokens": 100
}
```
**Response**
```json
{
  "response": "I'm doing well, thanks for asking!",
  "session_id": "user123",
  "turn": 1
}
```

### `POST /predict/reset`
Clears the conversation history for a session.

**Request**
```json
{"session_id": "user123"}
```
**Response**
```json
{"message": "Session 'user123' reset successfully"}
```

## curl Examples
```bash
# Start a conversation
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello! What do you like to do?", "session_id": "alice", "max_new_tokens": 100}'

# Continue the conversation (same session_id preserves context)
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"message": "That sounds interesting!", "session_id": "alice"}'

# List sessions
curl http://localhost:8000/sessions

# Reset session
curl -X POST http://localhost:8000/predict/reset \
  -H "Content-Type: application/json" \
  -d '{"session_id": "alice"}'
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
docker build -t conversational-ai .
docker run -p 8000:8000 -e MODEL_CACHE=/tmp/models conversational-ai
```

> **Note:** Session state is held in memory and will be lost on restart. For production use, replace the in-memory dict with Redis or a database.
