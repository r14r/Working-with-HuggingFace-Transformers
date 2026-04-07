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

MODEL_NAME = "facebook/detr-resnet-50"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")

detector = None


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
    global detector
    logger.info(f"Loading model: {MODEL_NAME}")
    detector = pipeline(
        "object-detection",
        model=MODEL_NAME,
        cache_dir=MODEL_CACHE,
    )
    logger.info("Model loaded successfully")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Object Detection API",
    description="Object detection using DETR (ResNet-50) from Facebook",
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


class BoundingBox(BaseModel):
    xmin: int
    ymin: int
    xmax: int
    ymax: int


class Detection(BaseModel):
    label: str
    score: float
    box: BoundingBox


class PredictRequest(BaseModel):
    image_base64: Optional[str] = Field(None, description="Base64-encoded image")
    image_url: Optional[str] = Field(None, description="URL of the image")
    threshold: Optional[float] = Field(0.9, ge=0.0, le=1.0)


class PredictResponse(BaseModel):
    detections: List[Detection]
    count: int


@app.get("/health")
def health():
    return {"status": "healthy", "app": "object-detection"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if detector is None:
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

        results = detector(image, threshold=request.threshold)
        detections = [
            Detection(
                label=r["label"],
                score=round(r["score"], 6),
                box=BoundingBox(
                    xmin=r["box"]["xmin"],
                    ymin=r["box"]["ymin"],
                    xmax=r["box"]["xmax"],
                    ymax=r["box"]["ymax"],
                ),
            )
            for r in results
        ]
        return PredictResponse(detections=detections, count=len(detections))
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
