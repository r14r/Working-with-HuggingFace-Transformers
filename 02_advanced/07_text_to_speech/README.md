# Text-to-Speech

## Overview
Neural Text-to-Speech synthesis using Facebook MMS-TTS model.

## Technology Stack
- **Backend**: FastAPI + Python 3.11
- **Model**: facebook/mms-tts-eng

## API Endpoints
- `GET /health` - Health check
- `POST /predict` - Convert text to WAV audio (returns audio/wav)

## Running with Docker
```bash
docker build -t adv-07 ./backend && docker run -p 8027:8000 adv-07
```
