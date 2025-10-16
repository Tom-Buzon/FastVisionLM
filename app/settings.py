from pydantic_settings import BaseSettings
import os, json
from .constants import MODEL_ID

CONFIG_FILENAME = "config.json"

class Settings(BaseSettings):
    # runtime tuning
    default_prompt: str = os.getenv("DEFAULT_PROMPT", "Describe this image in detail.")
    max_new_tokens: int = int(os.getenv("MAX_NEW_TOKENS", "128"))
    temperature: float = float(os.getenv("TEMPERATURE", "0.0"))
    top_p: float = float(os.getenv("TOP_P", "0.95"))
    data_dir: str = os.getenv("DATA_DIR", "/app/data")
    hf_token: str | None = os.getenv("HF_TOKEN", None)
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8000"))

def ensure_data_dir(path: str):
    os.makedirs(path, exist_ok=True)

def load_persisted_config(data_dir: str) -> dict:
    ensure_data_dir(data_dir)
    p = os.path.join(data_dir, CONFIG_FILENAME)
    if os.path.exists(p):
        try:
            return json.load(open(p, "r", encoding="utf-8"))
        except Exception:
            return {}
    return {}

def save_persisted_config(data_dir: str, cfg: dict):
    ensure_data_dir(data_dir)
    p = os.path.join(data_dir, CONFIG_FILENAME)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)
