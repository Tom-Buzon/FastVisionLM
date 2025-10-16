# fast_vlm_vision — Dockerized FastVLM‑0.5B (image → description)

A compact, production-friendly server exposing **`apple/FastVLM-0.5B` only** via:
- **REST API** (FastAPI)
- **Web UI** (single page, minimal but polished)
- **CLI** (upload an image from terminal)

The model is fixed (no model picker). You can still set the **default prompt** via UI/API.  
License note: the model is under **apple‑amlr** (research/non‑commercial).

---

## Quick start (CPU, default)

```bash
# Build
docker build -t fast_vlm_vision .

# Run => depuis doker ou alors en cli :
docker run --rm -it -p 8000:8000 \
  -v fastvlm_data:/app/data \
  fast_vlm_vision
```

Open: **http://localhost:8000**  
API docs: **http://localhost:8000/docs**

> Tip: Persist the Hugging Face cache to avoid re‑downloads:
> ```bash
> docker volume create hf_cache
> docker run --rm -it -p 8000:8000 \
>   -v fastvlm_data:/app/data -v hf_cache:/root/.cache/huggingface \
>   fast_vlm_vision
> ```

## Optional GPU

```bash
docker build -f Dockerfile.gpu -t fast_vlm_vision-gpu .
docker run --rm -it --gpus all -p 8000:8000 \
  -v fastvlm_data:/app/data fast_vlm_vision-gpu
```

---

## API

- `GET /health` → `{"status":"ok","model_id":"apple/FastVLM-0.5B"}`
- `GET /config` → current default prompt & generation settings
- `POST /config` (JSON body)
  ```json
  {
    "default_prompt": "Describe in French in 2 sentences.",
    "max_new_tokens": 160,
    "temperature": 0.0,
    "top_p": 0.95
  }
  ```
- `POST /describe` (multipart form)
  - fields: `image` (file, required), `prompt` (optional), `max_new_tokens`, `temperature`, `top_p`
  - returns:
    ```json
    {
      "text": "…",
      "model_id": "apple/FastVLM-0.5B",
      "prompt_used": "…",
      "elapsed_ms": 1234,
      "tokens_generated": 200
    }
    ```

### cURL example
```bash
curl -s -X POST http://localhost:8000/describe   -F image=@./your.jpg   -F prompt="Décris l’image en 2 phrases." | jq
```

---

## CLI

```bash
python -m app.cli ./your.jpg --prompt "Décris l’image."
# or
FASTVLM_URL=http://localhost:8000 python -m app.cli ./your.jpg
```

---

## Environment variables (optional)

- `HF_TOKEN` — Hugging Face token (read-only) if the model requires license acceptance.
- `DEFAULT_PROMPT` — initial default prompt (UI/API can override).
- `MAX_NEW_TOKENS`, `TEMPERATURE`, `TOP_P` — initial generation settings.
- `PORT` / `HOST` — server bind (default `8000` / `0.0.0.0`).
- `DATA_DIR` — where `config.json` is persisted (default `/app/data`).

> The server updates its config via `POST /config` and persists to `DATA_DIR/config.json`.

---

## Notes on generation flags

We **apply sampling settings via `generation_config`** to avoid warnings like:
> “The following generation flags are not valid and may be ignored: ['temperature', 'top_p'] …”

If `temperature=0`, we keep deterministic decoding (`do_sample=false`).  
If `temperature>0`, `do_sample=true` and we set `top_p` accordingly.

---

## Security & networking

- CORS is **open** (`*`) by default to allow calling from a browser hosted elsewhere.  
- Put this behind a reverse proxy if exposing publicly, and add auth if needed.

---

## License

- Code here: MIT.
- Model `apple/FastVLM-0.5B`: **apple‑amlr** (research/non‑commercial). Check the model card on Hugging Face.
