import os
import logging
from contextlib import asynccontextmanager
from typing import Any, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import pipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_NAME = "Salesforce/codegen-350M-mono"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/app/models")

state: dict[str, Any] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Loading model %s", MODEL_NAME)
    gen_pipeline = pipeline(
        "text-generation",
        model=MODEL_NAME,
        model_kwargs={"cache_dir": MODEL_CACHE},
        device_map="auto",
    )
    state["pipeline"] = gen_pipeline
    logger.info("Model loaded")
    yield
    state.clear()


app = FastAPI(title="Code Generation API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- Schemas ----------

class PredictRequest(BaseModel):
    prompt: str
    language: str = "python"
    max_new_tokens: int = 200
    temperature: float = 0.2
    top_p: float = 0.95


class CompleteRequest(BaseModel):
    code: str
    max_new_tokens: int = 150
    temperature: float = 0.2


# ---------- Helpers ----------

def generate(prompt: str, max_new_tokens: int, temperature: float, top_p: float) -> str:
    gen = state["pipeline"]
    results = gen(
        prompt,
        max_new_tokens=max_new_tokens,
        temperature=temperature,
        top_p=top_p,
        do_sample=temperature > 0,
        pad_token_id=gen.tokenizer.eos_token_id,
    )
    full_text: str = results[0]["generated_text"]
    if full_text.startswith(prompt):
        return full_text[len(prompt):]
    return full_text


# ---------- Endpoints ----------

@app.get("/health")
def health():
    return {"status": "healthy", "model": MODEL_NAME}


@app.post("/predict")
def predict(request: PredictRequest):
    if not request.prompt.strip():
        raise HTTPException(status_code=400, detail="prompt must not be empty")

    generated = generate(
        request.prompt,
        max_new_tokens=request.max_new_tokens,
        temperature=request.temperature,
        top_p=request.top_p,
    )

    return {
        "generated_code": request.prompt + generated,
        "language": request.language,
        "prompt": request.prompt,
    }


@app.post("/predict/complete")
def predict_complete(request: CompleteRequest):
    if not request.code.strip():
        raise HTTPException(status_code=400, detail="code must not be empty")

    generated = generate(
        request.code,
        max_new_tokens=request.max_new_tokens,
        temperature=request.temperature,
        top_p=0.95,
    )

    return {
        "completed_code": request.code + generated,
        "original_code": request.code,
    }


@app.get("/examples")
def examples():
    return {
        "examples": [
            {
                "language": "python",
                "prompt": "def fibonacci(n):",
                "description": "Generate a Fibonacci sequence function",
            },
            {
                "language": "python",
                "prompt": "def binary_search(arr, target):\n    # Binary search implementation\n",
                "description": "Implement binary search algorithm",
            },
            {
                "language": "javascript",
                "prompt": "function reverseString(str) {",
                "description": "Reverse a string in JavaScript",
            },
            {
                "language": "javascript",
                "prompt": "async function fetchData(url) {\n  // Fetch JSON data from a URL\n",
                "description": "Async fetch with error handling",
            },
            {
                "language": "sql",
                "prompt": "-- Query to find top 10 customers by total order value\nSELECT",
                "description": "SQL query for top customers by revenue",
            },
            {
                "language": "python",
                "prompt": "class Stack:\n    def __init__(self):",
                "description": "Implement a Stack data structure",
            },
        ]
    }
