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

MODEL_NAME = "t5-small"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")

generator = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global generator
    logger.info(f"Loading model: {MODEL_NAME}")
    generator = pipeline(
        "text2text-generation",
        model=MODEL_NAME,
        cache_dir=MODEL_CACHE,
    )
    logger.info("Model loaded successfully")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Text-to-Text Generation API",
    description="Text-to-text generation using T5-small (translation, summarization, Q&A)",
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
    text: str = Field(
        ...,
        example="translate English to German: Hello, how are you?",
        min_length=1,
    )
    max_length: Optional[int] = Field(128, ge=1, le=512)


class PredictResponse(BaseModel):
    generated_text: str
    input_text: str


class ExamplesResponse(BaseModel):
    examples: List[dict]


@app.get("/health")
def health():
    return {"status": "healthy", "app": "text2text-generation"}


@app.get("/examples", response_model=ExamplesResponse)
def examples():
    return ExamplesResponse(
        examples=[
            {
                "task": "translation_en_to_de",
                "description": "Translate English to German",
                "prompt": "translate English to German: Hello, how are you?",
            },
            {
                "task": "translation_en_to_fr",
                "description": "Translate English to French",
                "prompt": "translate English to French: The weather is beautiful today.",
            },
            {
                "task": "translation_en_to_ro",
                "description": "Translate English to Romanian",
                "prompt": "translate English to Romanian: I love programming.",
            },
            {
                "task": "summarization",
                "description": "Summarize a long text",
                "prompt": (
                    "summarize: The quick brown fox jumps over the lazy dog. "
                    "This is a classic pangram used in typography and keyboard testing. "
                    "It contains every letter of the English alphabet at least once."
                ),
            },
            {
                "task": "question",
                "description": "Answer a question given context",
                "prompt": (
                    "question: What is the capital of France? "
                    "context: France is a country in Western Europe. "
                    "Its capital city is Paris, which is known for the Eiffel Tower."
                ),
            },
        ]
    )


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if generator is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    try:
        results = generator(request.text, max_length=request.max_length)
        generated = results[0]["generated_text"]
        return PredictResponse(generated_text=generated, input_text=request.text)
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
