import base64
import io
import logging
import os
from contextlib import asynccontextmanager
from typing import List, Optional

import requests
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
from pydantic import BaseModel, Field
from transformers import pipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_NAME = "dandelin/vilt-b32-finetuned-vqa"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")

vqa_pipeline = None


def load_image_from_base64(data: str) -> Image.Image:
    image_bytes = base64.b64decode(data)
    return Image.open(io.BytesIO(image_bytes)).convert("RGB")


def load_image_from_url(url: str) -> Image.Image:
    from urllib.parse import urlparse
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError(f"URL scheme '{parsed.scheme}' is not allowed; use http or https")
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return Image.open(io.BytesIO(response.content)).convert("RGB")


@asynccontextmanager
async def lifespan(app: FastAPI):
    global vqa_pipeline
    logger.info(f"Loading model: {MODEL_NAME}")
    vqa_pipeline = pipeline(
        "visual-question-answering",
        model=MODEL_NAME,
        cache_dir=MODEL_CACHE,
    )
    logger.info("Model loaded successfully")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Visual Question Answering API",
    description="Visual Question Answering using ViLT fine-tuned on VQA v2",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PredictRequest(BaseModel):
    image_base64: Optional[str] = Field(None, description="Base64-encoded image")
    image_url: Optional[str] = Field(None, description="URL of the image")
    question: str = Field(..., example="What color is the sky?")
    top_k: Optional[int] = Field(3, ge=1, le=10)


class Answer(BaseModel):
    answer: str
    score: float


class PredictResponse(BaseModel):
    answers: List[Answer]
    question: str


@app.get("/health")
def health():
    return {"status": "healthy", "app": "visual-question-answering"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if vqa_pipeline is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    if not request.image_base64 and not request.image_url:
        raise HTTPException(
            status_code=422, detail="Provide either image_base64 or image_url"
        )
    try:
        if request.image_base64:
            image = load_image_from_base64(request.image_base64)
        else:
            image = load_image_from_url(request.image_url)

        results = vqa_pipeline(image, question=request.question, top_k=request.top_k)
        answers = [
            Answer(answer=r["answer"], score=round(r["score"], 6)) for r in results
        ]
        return PredictResponse(answers=answers, question=request.question)
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
