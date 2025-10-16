import io
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from PIL import Image
from pathlib import Path

from .inference import VLM05B
from .schemas import DescribeResponse, ConfigResponse, UpdateConfigRequest
from .settings import Settings, load_persisted_config, save_persisted_config, ensure_data_dir
from .constants import MODEL_ID

app = FastAPI(title="fast_vlm_vision — FastVLM-0.5B", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

STATIC_DIR = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

settings = Settings()
ensure_data_dir(settings.data_dir)
persisted = load_persisted_config(settings.data_dir)
for k in ["default_prompt","max_new_tokens","temperature","top_p"]:
    if k in persisted:
        setattr(settings, k, persisted[k])

vlm = None

@app.on_event("startup")
async def startup_event():
    global vlm
    try:
        vlm = VLM05B(settings.hf_token)
    except Exception as e:
        raise RuntimeError(f"Failed to load model '{MODEL_ID}': {e}")

@app.get("/health")
def health():
    return {"status": "ok", "model_id": MODEL_ID}

@app.get("/config", response_model=ConfigResponse)
def get_config():
    return ConfigResponse(
        default_prompt=settings.default_prompt,
        max_new_tokens=settings.max_new_tokens,
        temperature=settings.temperature,
        top_p=settings.top_p,
    )

@app.post("/config", response_model=ConfigResponse)
def update_config(req: UpdateConfigRequest):
    if req.default_prompt is not None:
        settings.default_prompt = req.default_prompt
    if req.max_new_tokens is not None:
        settings.max_new_tokens = int(req.max_new_tokens)
    if req.temperature is not None:
        settings.temperature = float(req.temperature)
    if req.top_p is not None:
        settings.top_p = float(req.top_p)
    save_persisted_config(settings.data_dir, {
        "default_prompt": settings.default_prompt,
        "max_new_tokens": settings.max_new_tokens,
        "temperature": settings.temperature,
        "top_p": settings.top_p,
    })
    return get_config()

@app.post("/describe", response_model=DescribeResponse)
async def describe(
    image: UploadFile = File(...),
    prompt: str | None = Form(None),
    max_new_tokens: int | None = Form(None),
    temperature: float | None = Form(None),
    top_p: float | None = Form(None),
):
    global vlm
    if vlm is None:
        raise HTTPException(status_code=500, detail="Model not initialized")

    data = await image.read()
    try:
        img = Image.open(io.BytesIO(data))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid image: {e}")

    used_prompt = prompt or settings.default_prompt
    used_max_new_tokens = max_new_tokens or settings.max_new_tokens
    used_temperature = settings.temperature if temperature is None else float(temperature)
    used_top_p = settings.top_p if top_p is None else float(top_p)

    try:
        text, elapsed_ms, tokens_generated = vlm.describe(
            img, used_prompt, used_max_new_tokens, used_temperature, used_top_p
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference error: {e}")

    return DescribeResponse(
        text=text,
        model_id=MODEL_ID,
        prompt_used=used_prompt,
        elapsed_ms=elapsed_ms,
        tokens_generated=tokens_generated,
    )

@app.get("/", response_class=HTMLResponse)
def index():
    with (STATIC_DIR / "index.html").open("r", encoding="utf-8") as f:
        return HTMLResponse(f.read())
