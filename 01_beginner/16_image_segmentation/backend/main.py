import base64
import io
import logging
import os
from contextlib import asynccontextmanager
from typing import List, Optional

import numpy as np
import requests
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
from pydantic import BaseModel, Field
from transformers import pipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_NAME = "facebook/detr-resnet-50-panoptic"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")

segmenter = None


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


def mask_to_base64(mask) -> str:
    """Convert a mask (PIL Image or numpy array) to a base64 PNG string."""
    if isinstance(mask, np.ndarray):
        mask_img = Image.fromarray((mask * 255).astype(np.uint8) if mask.max() <= 1 else mask.astype(np.uint8))
    elif isinstance(mask, Image.Image):
        mask_img = mask.convert("L")
    else:
        mask_array = np.array(mask)
        mask_img = Image.fromarray(mask_array.astype(np.uint8))

    buffer = io.BytesIO()
    mask_img.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


@asynccontextmanager
async def lifespan(app: FastAPI):
    global segmenter
    logger.info(f"Loading model: {MODEL_NAME}")
    segmenter = pipeline(
        "image-segmentation",
        model=MODEL_NAME,
        cache_dir=MODEL_CACHE,
    )
    logger.info("Model loaded successfully")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Image Segmentation API",
    description="Panoptic image segmentation using DETR ResNet-50 from Facebook",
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


class Segment(BaseModel):
    label: str
    score: Optional[float]
    mask_base64: str


class PredictResponse(BaseModel):
    segments: List[Segment]
    count: int


@app.get("/health")
def health():
    return {"status": "healthy", "app": "image-segmentation"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if segmenter is None:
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

        results = segmenter(image)
        segments = [
            Segment(
                label=r["label"],
                score=round(r["score"], 6) if r.get("score") is not None else None,
                mask_base64=mask_to_base64(r["mask"]),
            )
            for r in results
        ]
        return PredictResponse(segments=segments, count=len(segments))
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
