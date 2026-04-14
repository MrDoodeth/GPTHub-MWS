from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.api.dependencies import get_current_user
from app.models.user import User
from app.services.mws_gpt_client import get_client

router = APIRouter()


class ModelInfo(BaseModel):
    id: str
    name: str
    type: str  # text | vlm | asr | image_gen | embedding


# Static list of accessible MWS GPT models for this team
_KNOWN_MODELS: list[ModelInfo] = [
    # Arena Model — auto-routing: image gen, VLM, search, text LLM selection
    ModelInfo(id="arena", name="Arena Model", type="text"),
    # Text LLMs
    ModelInfo(id="Qwen3-235B-A22B-Instruct-2507-FP8", name="Qwen3 235B (flagship)", type="text"),
    ModelInfo(id="kimi-k2-instruct", name="Kimi K2 Instruct", type="text"),
    ModelInfo(id="gpt-oss-120b", name="GPT OSS 120B", type="text"),
    ModelInfo(id="glm-4.6-357b", name="GLM 4.6 357B", type="text"),
    ModelInfo(id="qwen3-coder-480b-a35b", name="Qwen3 Coder 480B", type="text"),
    ModelInfo(id="llama-3.3-70b-instruct", name="Llama 3.3 70B Instruct", type="text"),
    ModelInfo(id="qwen2.5-72b-instruct", name="Qwen2.5 72B Instruct", type="text"),
    ModelInfo(id="QwQ-32B", name="QwQ 32B", type="text"),
    ModelInfo(id="qwen3-32b", name="Qwen3 32B", type="text"),
    ModelInfo(id="deepseek-r1-distill-qwen-32b", name="DeepSeek R1 Distill Qwen 32B", type="text"),
    ModelInfo(id="gemma-3-27b-it", name="Gemma 3 27B IT", type="text"),
    ModelInfo(id="mws-gpt-alpha", name="MWS GPT Alpha", type="text"),
    ModelInfo(id="T-pro-it-1.0", name="T-pro IT 1.0", type="text"),
    ModelInfo(id="gpt-oss-20b", name="GPT OSS 20B", type="text"),
    ModelInfo(id="llama-3.1-8b-instruct", name="Llama 3.1 8B Instruct (fast)", type="text"),
    # Vision-Language Models
    ModelInfo(id="cotype-pro-vl-32b", name="Cotype Pro VL 32B", type="vlm"),
    ModelInfo(id="qwen3-vl-30b-a3b-instruct", name="Qwen3 VL 30B", type="vlm"),
    ModelInfo(id="qwen2.5-vl-72b", name="Qwen2.5 VL 72B", type="vlm"),
    ModelInfo(id="qwen2.5-vl", name="Qwen2.5 VL", type="vlm"),
    # Speech-to-Text
    ModelInfo(id="whisper-turbo-local", name="Whisper Turbo", type="asr"),
    ModelInfo(id="whisper-medium", name="Whisper Medium", type="asr"),
    # Image Generation
    ModelInfo(id="qwen-image", name="Qwen Image", type="image_gen"),
    ModelInfo(id="qwen-image-lightning", name="Qwen Image Lightning (fast)", type="image_gen"),
    # Embeddings
    ModelInfo(id="bge-m3", name="BGE M3 Embeddings", type="embedding"),
    ModelInfo(id="qwen3-embedding-8b", name="Qwen3 Embedding 8B", type="embedding"),
    ModelInfo(id="BAAI/bge-multilingual-gemma2", name="BGE Multilingual Gemma2", type="embedding"),
]


@router.get("/", response_model=list[ModelInfo])
async def list_models(user: User = Depends(get_current_user)):
    try:
        client = get_client()
        response = await client.models.list()
        known_by_id = {m.id: m for m in _KNOWN_MODELS}
        live_models = [
            known_by_id.get(m.id, ModelInfo(id=m.id, name=m.id, type="text"))
            for m in response.data
        ]
        return live_models if live_models else _KNOWN_MODELS
    except Exception:
        return _KNOWN_MODELS
