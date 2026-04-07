import os
import logging
from contextlib import asynccontextmanager
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from transformers import pipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_NAME = "gpt2"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")

generator = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global generator
    logger.info(f"Loading model: {MODEL_NAME}")
    generator = pipeline(
        "text-generation",
        model=MODEL_NAME,
        cache_dir=MODEL_CACHE,
    )
    logger.info("Model loaded successfully")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Text Generation API",
    description="Text generation using GPT-2",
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
    prompt: str = Field(..., example="The future of AI is", min_length=1)
    max_new_tokens: int = Field(default=100, ge=1, le=500)
    temperature: float = Field(default=0.7, ge=0.1, le=2.0)
    num_return_sequences: int = Field(default=1, ge=1, le=5)
    do_sample: Optional[bool] = Field(default=True)


class PredictResponse(BaseModel):
    generated_texts: List[str]


@app.get("/health")
def health():
    return {"status": "healthy", "app": "text-generation"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if generator is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    try:
        outputs = generator(
            request.prompt,
            max_new_tokens=request.max_new_tokens,
            temperature=request.temperature,
            num_return_sequences=request.num_return_sequences,
            do_sample=request.do_sample,
            pad_token_id=generator.tokenizer.eos_token_id,
        )
        generated_texts = [out["generated_text"] for out in outputs]
        return PredictResponse(generated_texts=generated_texts)
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
