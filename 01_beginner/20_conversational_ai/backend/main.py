import logging
import os
from contextlib import asynccontextmanager
from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from transformers import Conversation, pipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_NAME = "microsoft/DialoGPT-medium"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/tmp/models")

chatbot = None
# In-memory conversation store: session_id -> list of (user, bot) message tuples
conversation_store: Dict[str, List[Dict[str, str]]] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    global chatbot
    logger.info(f"Loading model: {MODEL_NAME}")
    chatbot = pipeline(
        "conversational",
        model=MODEL_NAME,
        cache_dir=MODEL_CACHE,
    )
    logger.info("Model loaded successfully")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Conversational AI API",
    description="Conversational AI using Microsoft DialoGPT-medium with session management",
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
    message: str = Field(..., example="Hello, how are you?", min_length=1)
    session_id: str = Field(..., example="user123")
    max_new_tokens: Optional[int] = Field(100, ge=1, le=500)


class PredictResponse(BaseModel):
    response: str
    session_id: str
    turn: int


class ResetRequest(BaseModel):
    session_id: str = Field(..., example="user123")


class SessionInfo(BaseModel):
    session_id: str
    turns: int


class SessionsResponse(BaseModel):
    sessions: List[SessionInfo]
    total: int


@app.get("/health")
def health():
    return {"status": "healthy", "app": "conversational-ai"}


@app.get("/sessions", response_model=SessionsResponse)
def list_sessions():
    sessions = [
        SessionInfo(session_id=sid, turns=len(history))
        for sid, history in conversation_store.items()
    ]
    return SessionsResponse(sessions=sessions, total=len(sessions))


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if chatbot is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    try:
        history = conversation_store.get(request.session_id, [])

        # Build a Conversation object from stored history
        conversation = Conversation()
        for turn in history:
            conversation.add_message({"role": "user", "content": turn["user"]})
            conversation.add_message({"role": "assistant", "content": turn["bot"]})

        conversation.add_message({"role": "user", "content": request.message})

        result = chatbot(
            conversation,
            max_new_tokens=request.max_new_tokens,
        )

        # Extract the latest assistant reply
        bot_reply = result.messages[-1]["content"]

        # Persist the new turn
        history.append({"user": request.message, "bot": bot_reply})
        conversation_store[request.session_id] = history

        return PredictResponse(
            response=bot_reply,
            session_id=request.session_id,
            turn=len(history),
        )
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/predict/reset")
def reset_session(request: ResetRequest):
    if request.session_id in conversation_store:
        del conversation_store[request.session_id]
        return {"message": f"Session '{request.session_id}' reset successfully"}
    return {"message": f"Session '{request.session_id}' not found (nothing to reset)"}
