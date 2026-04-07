# Speech Recognition (ASR)

## Overview
Automatic Speech Recognition using OpenAI Whisper model.

## Technology Stack
- **Backend**: FastAPI + Python 3.11
- **Model**: openai/whisper-base

## API Endpoints
- `GET /health` - Health check
- `POST /predict` - Upload audio file for transcription
- `POST /predict/url` - Transcribe from audio URL

## Running with Docker
```bash
docker build -t adv-06 ./backend && docker run -p 8026:8000 adv-06
```
