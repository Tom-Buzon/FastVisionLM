from pydantic import BaseModel, Field
from typing import Optional

class DescribeResponse(BaseModel):
    text: str
    model_id: str
    prompt_used: str
    elapsed_ms: int
    tokens_generated: Optional[int] = None

class ConfigResponse(BaseModel):
    default_prompt: str
    max_new_tokens: int
    temperature: float
    top_p: float

class UpdateConfigRequest(BaseModel):
    default_prompt: Optional[str] = Field(None, description="New default prompt")
    max_new_tokens: Optional[int] = None
    temperature: Optional[float] = None
    top_p: Optional[float] = None
