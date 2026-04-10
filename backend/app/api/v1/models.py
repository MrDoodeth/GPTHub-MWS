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


# Static list of known MWS GPT models (supplement with live /models call)
_KNOWN_MODELS: list[ModelInfo] = [
    # Text LLMs
    ModelInfo(id="qwen3-235b-a22b-instruct", name="Qwen3 235B Instruct", type="text"),
    ModelInfo(id="mts-anya", name="MTS Anya", type="text"),
    ModelInfo(id="gpt-oss-120b", name="GPT OSS 120B", type="text"),
    ModelInfo(id="deepseek-r1-distill-qwen-14b", name="DeepSeek R1 Distill Qwen 14B", type="text"),
    # Vision-Language Models
    ModelInfo(id="cotype-pro-vl-32b", name="Cotype Pro VL 32B", type="vlm"),
    ModelInfo(id="qwen2.5-vl-32b-instruct-awq", name="Qwen2.5 VL 32B Instruct", type="vlm"),
    # Speech-to-Text
    ModelInfo(id="whisper-turbo-local-preview", name="Whisper Turbo", type="asr"),
    ModelInfo(id="whisper-medium-local-preview", name="Whisper Medium", type="asr"),
    # Image Generation
    ModelInfo(id="sd3.5-large-image", name="Stable Diffusion 3.5 Large", type="image_gen"),
    ModelInfo(id="sdxl-lightning-image", name="SDXL Lightning", type="image_gen"),
    ModelInfo(id="qwen-image", name="Qwen Image", type="image_gen"),
    ModelInfo(id="z-image-turbo", name="Z Image Turbo", type="image_gen"),
    # Embeddings
    ModelInfo(id="bge-m3", name="BGE M3 Embeddings", type="embedding"),
]


@router.get("/", response_model=list[ModelInfo])
async def list_models(user: User = Depends(get_current_user)):
    try:
        client = get_client()
        response = await client.models.list()
        live_models = [
            ModelInfo(id=m.id, name=m.id, type="text") for m in response.data
        ]
        return live_models if live_models else _KNOWN_MODELS
    except Exception:
        return _KNOWN_MODELS
