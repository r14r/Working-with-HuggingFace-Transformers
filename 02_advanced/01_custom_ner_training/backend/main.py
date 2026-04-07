import os
import logging
from contextlib import asynccontextmanager
from typing import Any, Optional

import numpy as np
import torch
from datasets import Dataset
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import (
    AutoModelForTokenClassification,
    AutoTokenizer,
    DataCollatorForTokenClassification,
    Trainer,
    TrainingArguments,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_NAME = "dslim/bert-base-NER"
MODEL_CACHE = os.getenv("MODEL_CACHE", "/app/models")

state: dict[str, Any] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Loading model %s", MODEL_NAME)
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, cache_dir=MODEL_CACHE)
    model = AutoModelForTokenClassification.from_pretrained(MODEL_NAME, cache_dir=MODEL_CACHE)
    model.eval()
    state["tokenizer"] = tokenizer
    state["model"] = model
    logger.info("Model loaded")
    yield
    state.clear()


app = FastAPI(title="Custom NER Training Pipeline", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- Schemas ----------

class PredictRequest(BaseModel):
    text: str


class AnnotatedSentence(BaseModel):
    tokens: list[str]
    labels: list[str]


class DatasetPrepareRequest(BaseModel):
    sentences: list[AnnotatedSentence]


class TrainConfigRequest(BaseModel):
    num_train_epochs: int = 3
    per_device_train_batch_size: int = 8
    output_dir: str = "./ner_model"
    learning_rate: float = 2e-5


class TrainStartRequest(BaseModel):
    sentences: list[AnnotatedSentence]
    num_steps: int = 2


# ---------- Helpers ----------

def run_ner_inference(text: str) -> list[dict]:
    tokenizer = state["tokenizer"]
    model = state["model"]

    encoding = tokenizer(text, return_tensors="pt", return_offsets_mapping=True, truncation=True)
    offset_mapping = encoding.pop("offset_mapping")[0].tolist()

    with torch.no_grad():
        outputs = model(**encoding)

    logits = outputs.logits[0]
    predictions = torch.argmax(logits, dim=-1).tolist()
    id2label = model.config.id2label

    entities = []
    input_ids = encoding["input_ids"][0].tolist()
    tokens = tokenizer.convert_ids_to_tokens(input_ids)
    scores = torch.softmax(logits, dim=-1).max(dim=-1).values.tolist()

    current_entity: Optional[dict] = None

    for idx, (token, pred_id, score, (start, end)) in enumerate(
        zip(tokens, predictions, scores, offset_mapping)
    ):
        if token in (tokenizer.cls_token, tokenizer.sep_token, tokenizer.pad_token):
            continue
        if start == 0 and end == 0:
            continue

        label = id2label[pred_id]

        if token.startswith("##"):
            if current_entity:
                current_entity["word"] += token[2:]
                current_entity["end"] = end
            continue

        if label.startswith("B-") or (label.startswith("I-") and current_entity is None):
            if current_entity:
                entities.append(current_entity)
            current_entity = {
                "word": token,
                "entity": label,
                "score": round(score, 4),
                "start": start,
                "end": end,
            }
        elif label.startswith("I-") and current_entity:
            current_entity["word"] += f" {token}"
            current_entity["end"] = end
            current_entity["score"] = round(
                (current_entity["score"] + score) / 2, 4
            )
        else:
            if current_entity:
                entities.append(current_entity)
                current_entity = None

    if current_entity:
        entities.append(current_entity)

    return entities


def build_label_mappings(sentences: list[AnnotatedSentence]) -> tuple[dict, dict]:
    label_set = set()
    for s in sentences:
        label_set.update(s.labels)
    sorted_labels = sorted(label_set)
    label2id = {l: i for i, l in enumerate(sorted_labels)}
    id2label = {i: l for l, i in label2id.items()}
    return label2id, id2label


def tokenize_and_align_labels(sentences: list[AnnotatedSentence], tokenizer, label2id: dict):
    all_input_ids, all_attention_masks, all_labels = [], [], []

    for sentence in sentences:
        tokenized = tokenizer(
            sentence.tokens,
            is_split_into_words=True,
            truncation=True,
            padding="max_length",
            max_length=128,
        )
        word_ids = tokenized.word_ids()
        aligned_labels = []
        prev_word_id = None
        for word_id in word_ids:
            if word_id is None:
                aligned_labels.append(-100)
            elif word_id != prev_word_id:
                aligned_labels.append(label2id.get(sentence.labels[word_id], 0))
            else:
                lbl = sentence.labels[word_id]
                if lbl.startswith("B-"):
                    lbl = "I-" + lbl[2:]
                aligned_labels.append(label2id.get(lbl, label2id.get(sentence.labels[word_id], 0)))
            prev_word_id = word_id

        all_input_ids.append(tokenized["input_ids"])
        all_attention_masks.append(tokenized["attention_mask"])
        all_labels.append(aligned_labels)

    return {
        "input_ids": all_input_ids,
        "attention_mask": all_attention_masks,
        "labels": all_labels,
    }


# ---------- Endpoints ----------

@app.get("/health")
def health():
    return {"status": "healthy", "model": MODEL_NAME}


@app.post("/predict")
def predict(request: PredictRequest):
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="text must not be empty")
    entities = run_ner_inference(request.text)
    return {"entities": entities}


@app.post("/dataset/prepare")
def dataset_prepare(request: DatasetPrepareRequest):
    if not request.sentences:
        raise HTTPException(status_code=400, detail="sentences must not be empty")

    label2id, id2label = build_label_mappings(request.sentences)

    prepared = []
    for sentence in request.sentences:
        if len(sentence.tokens) != len(sentence.labels):
            raise HTTPException(
                status_code=400,
                detail="tokens and labels must have the same length",
            )
        prepared.append(
            {"tokens": sentence.tokens, "bio_labels": sentence.labels}
        )

    return {
        "prepared_dataset": prepared,
        "label2id": label2id,
        "id2label": id2label,
        "num_examples": len(prepared),
    }


@app.post("/train/config")
def train_config(request: TrainConfigRequest):
    config = {
        "output_dir": request.output_dir,
        "num_train_epochs": request.num_train_epochs,
        "per_device_train_batch_size": request.per_device_train_batch_size,
        "learning_rate": request.learning_rate,
        "weight_decay": 0.01,
        "evaluation_strategy": "no",
        "save_strategy": "no",
        "logging_steps": 1,
        "push_to_hub": False,
    }
    return {"training_config": config}


@app.post("/train/start")
def train_start(request: TrainStartRequest):
    if not request.sentences:
        raise HTTPException(status_code=400, detail="sentences must not be empty")

    tokenizer = state["tokenizer"]
    label2id, id2label = build_label_mappings(request.sentences)
    num_labels = len(label2id)

    encoded = tokenize_and_align_labels(request.sentences, tokenizer, label2id)
    dataset = Dataset.from_dict(encoded)

    model = AutoModelForTokenClassification.from_pretrained(
        MODEL_NAME,
        cache_dir=MODEL_CACHE,
        num_labels=num_labels,
        id2label=id2label,
        label2id=label2id,
        ignore_mismatched_sizes=True,
    )

    data_collator = DataCollatorForTokenClassification(tokenizer)

    training_args = TrainingArguments(
        output_dir="./ner_finetune_tmp",
        max_steps=request.num_steps,
        per_device_train_batch_size=1,
        learning_rate=2e-5,
        logging_steps=1,
        save_strategy="no",
        no_cuda=not torch.cuda.is_available(),
        report_to="none",
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=dataset,
        data_collator=data_collator,
        tokenizer=tokenizer,
    )

    train_result = trainer.train()
    final_loss = round(train_result.training_loss, 6) if train_result.training_loss else None

    return {
        "status": "completed",
        "steps_run": request.num_steps,
        "final_loss": final_loss,
    }
