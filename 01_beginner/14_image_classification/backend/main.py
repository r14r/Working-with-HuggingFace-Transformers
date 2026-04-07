import base64
import io
import logging
import os
from contextlib import asynccontextmanager
from typing import List, Optional

import requests
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
from pydantic import BaseModel, Field
from transformers import pipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_NAME = "google/vit-base-patch16-224"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")

classifier = None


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
    global classifier
    logger.info(f"Loading model: {MODEL_NAME}")
    classifier = pipeline(
        "image-classification",
        model=MODEL_NAME,
        cache_dir=MODEL_CACHE,
    )
    logger.info("Model loaded successfully")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Image Classification API",
    description="Image classification using Vision Transformer (ViT) base patch16-224",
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
    top_k: Optional[int] = Field(5, ge=1, le=20)


class Prediction(BaseModel):
    label: str
    score: float


class PredictResponse(BaseModel):
    predictions: List[Prediction]


def run_classification(image: Image.Image, top_k: int) -> PredictResponse:
    results = classifier(image, top_k=top_k)
    predictions = [
        Prediction(label=r["label"], score=round(r["score"], 6)) for r in results
    ]
    return PredictResponse(predictions=predictions)


@app.get("/health")
def health():
    return {"status": "healthy", "app": "image-classification"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if classifier is None:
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
        return run_classification(image, request.top_k)
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/predict/upload", response_model=PredictResponse)
async def predict_upload(file: UploadFile = File(...), top_k: int = 5):
    if classifier is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        return run_classification(image, top_k)
    except Exception as e:
        logger.error(f"Upload prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
