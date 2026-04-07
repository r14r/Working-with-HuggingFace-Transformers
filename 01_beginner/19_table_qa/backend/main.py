import logging
import os
from contextlib import asynccontextmanager
from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from transformers import pipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_NAME = "google/tapas-base-finetuned-wtq"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")

tqa_pipeline = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global tqa_pipeline
    logger.info(f"Loading model: {MODEL_NAME}")
    tqa_pipeline = pipeline(
        "table-question-answering",
        model=MODEL_NAME,
        cache_dir=MODEL_CACHE,
    )
    logger.info("Model loaded successfully")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Table Question Answering API",
    description="Table QA using TAPAS fine-tuned on WikiTableQuestions",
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
    table: Dict[str, List[str]] = Field(
        ...,
        example={
            "Name": ["Alice", "Bob", "Charlie"],
            "Age": ["30", "25", "35"],
            "Salary": ["50000", "45000", "60000"],
        },
    )
    query: str = Field(..., example="What is the average salary?")


class Coordinate(BaseModel):
    row: int
    col: int


class PredictResponse(BaseModel):
    answer: str
    aggregator: Optional[str]
    cells: List[str]
    coordinates: List[List[int]]


@app.get("/health")
def health():
    return {"status": "healthy", "app": "table-qa"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if tqa_pipeline is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    if not request.table:
        raise HTTPException(status_code=422, detail="table cannot be empty")
    try:
        result = tqa_pipeline(table=request.table, query=request.query)

        cells = result.get("cells", [])
        coordinates = result.get("coordinates", [])
        # Normalise coordinates to List[List[int]]
        normalised_coords = [
            list(coord) if not isinstance(coord, list) else coord
            for coord in coordinates
        ]

        return PredictResponse(
            answer=result.get("answer", ""),
            aggregator=result.get("aggregator"),
            cells=cells,
            coordinates=normalised_coords,
        )
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
