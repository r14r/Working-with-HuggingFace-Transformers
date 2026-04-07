import io
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from transformers import VitsModel, AutoTokenizer
import torch
import scipy.io.wavfile as wav
import numpy as np

MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")
MODEL_NAME = "facebook/mms-tts-eng"
state = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    state["tokenizer"] = AutoTokenizer.from_pretrained(MODEL_NAME, cache_dir=MODEL_CACHE)
    state["model"] = VitsModel.from_pretrained(MODEL_NAME, cache_dir=MODEL_CACHE)
    state["model"].eval()
    yield
    state.clear()

app = FastAPI(title="Text-to-Speech", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class TTSRequest(BaseModel):
    text: str

@app.get("/health")
def health():
    return {"status": "healthy", "app": "text-to-speech"}

@app.post("/predict")
def predict(req: TTSRequest):
    inputs = state["tokenizer"](req.text, return_tensors="pt")
    with torch.no_grad():
        output = state["model"](**inputs).waveform
    audio = output.squeeze().cpu().numpy()
    audio_int16 = (audio * 32767).astype(np.int16)
    sample_rate = state["model"].config.sampling_rate
    buf = io.BytesIO()
    wav.write(buf, sample_rate, audio_int16)
    buf.seek(0)
    return StreamingResponse(buf, media_type="audio/wav",
                             headers={"Content-Disposition": "attachment; filename=speech.wav"})
