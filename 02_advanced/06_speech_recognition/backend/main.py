import os
import tempfile
from contextlib import asynccontextmanager
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import pipeline

MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")
state = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    state["pipe"] = pipeline("automatic-speech-recognition", model="openai/whisper-base",
                             cache_dir=MODEL_CACHE, return_timestamps=True)
    yield
    state.clear()

app = FastAPI(title="Speech Recognition (ASR)", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/health")
def health():
    return {"status": "healthy", "app": "speech-recognition"}

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    suffix = os.path.splitext(file.filename or "audio.wav")[1] or ".wav"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        result = state["pipe"](tmp_path)
        return {"text": result.get("text", ""), "chunks": result.get("chunks", [])}
    finally:
        os.unlink(tmp_path)

class URLRequest(BaseModel):
    audio_url: str

@app.post("/predict/url")
def predict_url(req: URLRequest):
    import requests as req_lib
    parsed = req_lib.utils.urlparse(req.audio_url)
    if parsed.scheme not in ("http", "https"):
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="Only http/https URLs are allowed")
    resp = req_lib.get(req.audio_url, timeout=30)
    resp.raise_for_status()
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp.write(resp.content)
        tmp_path = tmp.name
    try:
        result = state["pipe"](tmp_path)
        return {"text": result.get("text", ""), "chunks": result.get("chunks", [])}
    finally:
        os.unlink(tmp_path)
