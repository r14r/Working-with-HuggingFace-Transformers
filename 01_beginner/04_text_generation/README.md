# 04 – Text Generation

## Overview

This app generates coherent text continuations from a given prompt using GPT-2. You can control creativity with `temperature`, length with `max_new_tokens`, and get multiple candidates with `num_return_sequences`. It is useful for creative writing assistance, autocomplete, and prototyping generative features.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Runtime | Python 3.11 |
| API Framework | FastAPI 0.115 |
| Server | Uvicorn |
| ML Framework | HuggingFace Transformers 4.46 + PyTorch 2.4 |
| Containerisation | Docker |

---

## HuggingFace Model

| Property | Value |
|---|---|
| **Model** | `gpt2` |
| **Task** | `text-generation` |
| **Description** | OpenAI's GPT-2 (117 M parameters) — a Transformer-based language model pre-trained on WebText. Generates fluent English text and is an excellent starting point for text generation tasks. |

---

## API Endpoints

### `GET /health`
```bash
curl http://localhost:8000/health
# {"status":"healthy","app":"text-generation"}
```

### `POST /predict`
Generate text continuation(s) from a prompt.

**Request body**

| Field | Type | Default | Description |
|---|---|---|---|
| `prompt` | string | required | The seed text to continue |
| `max_new_tokens` | int | `100` | Maximum tokens to generate (1–500) |
| `temperature` | float | `0.7` | Sampling temperature (0.1–2.0) |
| `num_return_sequences` | int | `1` | Number of candidates (1–5) |
| `do_sample` | bool | `true` | Enable sampling (false = greedy) |

```json
{
  "prompt": "The future of AI is",
  "max_new_tokens": 100,
  "temperature": 0.7,
  "num_return_sequences": 1
}
```

**Response**
```json
{
  "generated_texts": [
    "The future of AI is bright. In the coming years, we will see..."
  ]
}
```

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"prompt": "The future of AI is", "max_new_tokens": 80, "temperature": 0.8}'
```

---

## Running Locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
cd backend
uvicorn main:app --reload --port 8000
```

Interactive docs: <http://localhost:8000/docs>

---

## Docker

```bash
docker build -t text-generation-api ./backend

docker run -p 8000:8000 \
  -e MODEL_CACHE=/models \
  -v $(pwd)/model-cache:/models \
  text-generation-api
```
