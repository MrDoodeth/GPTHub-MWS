"""Maps request types to MWS GPT model names."""
from app.config import settings
from app.services.router_service import RequestType


def get_model_for_type(request_type: RequestType, override: str | None = None) -> str:
    if override:
        return override
    mapping = {
        RequestType.TEXT: settings.model_text,
        RequestType.IMAGE_ANALYSIS: settings.model_vlm,
        RequestType.IMAGE_GENERATION: settings.model_image_gen,
        RequestType.AUDIO: settings.model_asr,
        RequestType.FILE_QA: settings.model_text,
        RequestType.SEARCH: settings.model_text,
        RequestType.WEB_PARSE: settings.model_text,
    }
    return mapping.get(request_type, settings.model_text)
