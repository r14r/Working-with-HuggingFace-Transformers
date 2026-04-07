import os
import logging
from contextlib import asynccontextmanager
from typing import Any, Dict

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from transformers import pipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")

LANGUAGE_PAIR_MODELS: Dict[str, str] = {
    "en-fr": "Helsinki-NLP/opus-mt-en-fr",
    "en-de": "Helsinki-NLP/opus-mt-en-de",
    "en-es": "Helsinki-NLP/opus-mt-en-es",
    "en-zh": "Helsinki-NLP/opus-mt-en-zh",
}

# Cache of loaded translation pipelines keyed by language pair
loaded_models: Dict[str, Any] = {}


def get_translator(source_lang: str, target_lang: str):
    """Return a cached translator pipeline, loading it on first use."""
    pair = f"{source_lang}-{target_lang}"
    if pair not in LANGUAGE_PAIR_MODELS:
        raise HTTPException(
            status_code=422,
            detail=f"Unsupported language pair '{pair}'. Supported: {list(LANGUAGE_PAIR_MODELS.keys())}",
        )
    if pair not in loaded_models:
        model_name = LANGUAGE_PAIR_MODELS[pair]
        logger.info(f"Loading translation model: {model_name}")
        loaded_models[pair] = pipeline(
            "translation",
            model=model_name,
            cache_dir=MODEL_CACHE,
        )
        logger.info(f"Translation model '{model_name}' loaded")
    return loaded_models[pair]


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Pre-load the default en-fr model at startup
    get_translator("en", "fr")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Translation API",
    description="Neural machine translation using Helsinki-NLP Opus-MT models",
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
    text: str = Field(..., example="Hello, how are you?", min_length=1)
    source_lang: str = Field(default="en", example="en")
    target_lang: str = Field(default="fr", example="fr")


class PredictResponse(BaseModel):
    translated_text: str
    source_lang: str
    target_lang: str
    model_used: str


class SupportedPairsResponse(BaseModel):
    supported_pairs: Dict[str, str]


@app.get("/health")
def health():
    return {"status": "healthy", "app": "translation"}


@app.get("/supported-pairs", response_model=SupportedPairsResponse)
def supported_pairs():
    return SupportedPairsResponse(supported_pairs=LANGUAGE_PAIR_MODELS)


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    translator = get_translator(request.source_lang, request.target_lang)
    pair = f"{request.source_lang}-{request.target_lang}"
    try:
        result = translator(request.text)
        return PredictResponse(
            translated_text=result[0]["translation_text"],
            source_lang=request.source_lang,
            target_lang=request.target_lang,
            model_used=LANGUAGE_PAIR_MODELS[pair],
        )
    except Exception as e:
        logger.error(f"Translation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
