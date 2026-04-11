"""
LLM-based model selector — uses a small, fast model to analyze the user's
message and choose the most appropriate model from the available list.

Falls back to regex-based routing if the LLM call fails.
"""
import json

from app.config import settings
from app.core.logging import get_logger
from app.services.mws_gpt_client import get_client
from app.services.router_service import RequestType, detect_request_type

logger = get_logger(__name__)

# Only text/task models visible to the router — excludes ASR, embedding, image gen
# because those are selected by explicit detection (image in message, audio, etc.)
_ROUTABLE_MODELS = [
    {
        "id": "Qwen3-235B-A22B-Instruct-2507-FP8",
        "description": "Best general-purpose model. Use for complex reasoning, analysis, writing, coding.",
    },
    {
        "id": "kimi-k2-instruct",
        "description": "Strong reasoning and coding model. Use for hard logic, math, or code tasks.",
    },
    {
        "id": "gpt-oss-120b",
        "description": "Large general-purpose model. Good for long documents and creative tasks.",
    },
    {
        "id": "qwen3-coder-480b-a35b",
        "description": "Specialised code model. Use when the request is primarily about programming.",
    },
    {
        "id": "glm-4.6-357b",
        "description": "Large multilingual model. Good for Russian-language tasks.",
    },
    {
        "id": "deepseek-r1-distill-qwen-32b",
        "description": "Reasoning / chain-of-thought model. Use for step-by-step problem solving.",
    },
    {
        "id": "qwen3-32b",
        "description": "Compact but capable model. Good default for everyday questions.",
    },
    {
        "id": "cotype-pro-vl-32b",
        "description": "Vision-language model. Use when the user sends an image or asks about visual content.",
    },
    {
        "id": "qwen3-vl-30b-a3b-instruct",
        "description": "Alternative vision-language model for image understanding tasks.",
    },
]

_ROUTER_SYSTEM_PROMPT = """\
You are a model routing assistant. Your only job is to select the best AI model for the given user message.

Available models:
{model_list}

Rules:
- If the message contains an image or asks about visual/image content → choose a vision model (cotype-pro-vl-32b or qwen3-vl-30b-a3b-instruct).
- If the message is primarily about writing code or debugging → choose qwen3-coder-480b-a35b.
- If the message requires step-by-step reasoning or math → choose deepseek-r1-distill-qwen-32b or kimi-k2-instruct.
- For Russian-language casual conversation or creative writing → glm-4.6-357b or Qwen3-235B-A22B-Instruct-2507-FP8.
- For complex analysis or detailed answers → Qwen3-235B-A22B-Instruct-2507-FP8 or gpt-oss-120b.
- Default for simple everyday questions → qwen3-32b.

Respond with ONLY a valid JSON object on a single line, no markdown, no explanation:
{"model": "<model_id>"}
"""


def _build_model_list_text() -> str:
    lines = []
    for m in _ROUTABLE_MODELS:
        lines.append(f'- {m["id"]}: {m["description"]}')
    return "\n".join(lines)


async def select_model(
    user_message: str,
    has_image: bool = False,
    fallback_model: str | None = None,
) -> str:
    """
    Ask a small, cheap model to pick the best model for the request.
    Returns a model ID string. Never raises — always falls back.
    """
    # Fast path: obvious special cases don't need LLM routing
    if has_image:
        return settings.model_vlm

    try:
        client = get_client()
        model_list_text = _build_model_list_text()
        system_prompt = _ROUTER_SYSTEM_PROMPT.format(model_list=model_list_text)

        response = await client.chat.completions.create(
            model=settings.model_router,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message[:1000]},  # truncate for speed
            ],
            stream=False,
            max_tokens=50,
            temperature=0.0,
        )

        raw = (response.choices[0].message.content or "").strip()
        # Strip markdown code fences if present
        raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        parsed = json.loads(raw)
        chosen = parsed.get("model", "").strip()

        # Validate: ensure it's in our known list
        valid_ids = {m["id"] for m in _ROUTABLE_MODELS}
        if chosen in valid_ids:
            logger.info("llm_model_routing", chosen=chosen, message_snippet=user_message[:80])
            return chosen

        logger.warning("llm_router_returned_unknown_model", raw=raw, fallback=settings.model_text)

    except Exception as exc:
        logger.warning("llm_router_failed", error=str(exc), fallback=settings.model_text)

    # Fallback: regex-based detection
    if fallback_model:
        return fallback_model
    request_type = detect_request_type(user_message)
    from app.orchestrator.model_router import get_model_for_type
    return get_model_for_type(request_type)
