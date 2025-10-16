import time, torch
from typing import Optional
from PIL import Image
from transformers import AutoTokenizer, AutoModelForCausalLM
from .constants import MODEL_ID, IMAGE_TOKEN_INDEX

class VLM05B:
    def __init__(self, hf_token: Optional[str] = None):
        auth = {"token": hf_token} if hf_token else {}
        self.tok = AutoTokenizer.from_pretrained(MODEL_ID, trust_remote_code=True, **auth)
        # CPU-friendly by default; if CUDA exists, half precision is okay
        dtype = torch.float16 if torch.cuda.is_available() else torch.float32
        self.model = AutoModelForCausalLM.from_pretrained(
            MODEL_ID,
            torch_dtype=dtype,
            device_map="auto",
            trust_remote_code=True,
            **auth,
        )

    @torch.inference_mode()
    def describe(self, image: Image.Image, prompt: str, max_new_tokens: int = 128, temperature: float = 0.0, top_p: float = 0.95):
        # Compose a chat with an <image> token per the model card
        messages = [{"role": "user", "content": f"<image>\n{prompt}"}]
        rendered = self.tok.apply_chat_template(messages, add_generation_prompt=True, tokenize=False)
        pre, post = rendered.split("<image>", 1)

        pre_ids  = self.tok(pre,  return_tensors="pt", add_special_tokens=False).input_ids
        post_ids = self.tok(post, return_tensors="pt", add_special_tokens=False).input_ids
        img_tok = torch.tensor([[IMAGE_TOKEN_INDEX]], dtype=pre_ids.dtype)
        input_ids = torch.cat([pre_ids, img_tok, post_ids], dim=1).to(self.model.device)
        attention_mask = torch.ones_like(input_ids, device=self.model.device)

        # Vision processing from the model's tower
        img_rgb = image.convert("RGB")
        px = self.model.get_vision_tower().image_processor(images=img_rgb, return_tensors="pt")["pixel_values"]
        px = px.to(self.model.device, dtype=self.model.dtype)

        # Avoid warnings by using generation_config instead of passing unknown kwargs
        from transformers import GenerationConfig
        base_cfg = {}
        try:
            base_cfg = self.model.generation_config.to_dict()
        except Exception:
            base_cfg = {}
        if temperature is not None:
            base_cfg['temperature'] = float(temperature)
            base_cfg['do_sample'] = (float(temperature) > 0.0)
        if top_p is not None:
            base_cfg['top_p'] = float(top_p)
        gc = GenerationConfig(**base_cfg)

        start = time.time()
        out = self.model.generate(
            inputs=input_ids,
            attention_mask=attention_mask,
            images=px,
            max_new_tokens=int(max_new_tokens),
            generation_config=gc,
        )
        elapsed_ms = int((time.time() - start) * 1000)
        text = self.tok.decode(out[0], skip_special_tokens=True)
        tokens_generated = out.shape[-1] - input_ids.shape[-1] if hasattr(out, "shape") else None
        return text, elapsed_ms, tokens_generated
