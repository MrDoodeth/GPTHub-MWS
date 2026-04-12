"""
OpenAI-compatible adapter — exposes /v1/models and /v1/chat/completions
so that OpenWebUI can talk to this backend.

Auth:   Bearer token validated against settings.openwebui_api_key
        (falls back to settings.mws_gpt_api_key if not set).
User:   resolved from X-OpenWebUI-User-Email header (forwarded by OpenWebUI when
        ENABLE_FORWARD_USER_INFO_HEADERS=true).  Falls back to a lazy-created
        shared service user so memory still works without the header.
Routing: LLM-based model selection via ModelSelectorService (falls back to regex).
Deep Research: triggered by features.deep_research == true in the request body.
Files/Notes:   files[] from the request body are extracted and injected as context.
Multimodal:    image_url content parts are detected and routed to VLM.
"""
import json
import time
import uuid
from typing import AsyncGenerator

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.dependencies import get_db
from app.config import settings
from app.core.logging import get_logger
from app.core.security import hash_password
from app.models.user import User
from app.orchestrator.memory_manager import MemoryManager
from app.services import deep_research_service
from app.services import model_selector_service
from app.services.chat_service import ChatService
from app.services.image_service import ImageService
from app.services.memory_service import MemoryService
from app.services.router_service import RequestType, detect_request_type
from app.services.search_service import SearchService
from app.services.web_parser_service import WebParserService

import re

logger = get_logger(__name__)
router = APIRouter()

_URL_PATTERN = re.compile(r"https?://\S+")

# ── Service user ──────────────────────────────────────────────────────────────

_SERVICE_USER_EMAIL = "openwebui-service@internal"
_SERVICE_USER_USERNAME = "openwebui-service"

# ── Models list (only accessible models for this team) ────────────────────────

_MODELS = [
    # Arena (auto-routing)
    {"id": "arena", "name": "Arena — Auto-select best model"},
    # Text
    {"id": "Qwen3-235B-A22B-Instruct-2507-FP8", "name": "Qwen3 235B (flagship)"},
    {"id": "kimi-k2-instruct", "name": "Kimi K2 Instruct"},
    {"id": "gpt-oss-120b", "name": "GPT OSS 120B"},
    {"id": "glm-4.6-357b", "name": "GLM 4.6 357B"},
    {"id": "qwen3-coder-480b-a35b", "name": "Qwen3 Coder 480B"},
    {"id": "llama-3.3-70b-instruct", "name": "Llama 3.3 70B Instruct"},
    {"id": "qwen2.5-72b-instruct", "name": "Qwen2.5 72B Instruct"},
    {"id": "QwQ-32B", "name": "QwQ 32B"},
    {"id": "qwen3-32b", "name": "Qwen3 32B"},
    {"id": "deepseek-r1-distill-qwen-32b", "name": "DeepSeek R1 Distill 32B"},
    {"id": "gemma-3-27b-it", "name": "Gemma 3 27B IT"},
    {"id": "mws-gpt-alpha", "name": "MWS GPT Alpha"},
    {"id": "T-pro-it-1.0", "name": "T-pro IT 1.0"},
    {"id": "gpt-oss-20b", "name": "GPT OSS 20B"},
    {"id": "llama-3.1-8b-instruct", "name": "Llama 3.1 8B (fast)"},
    # Vision
    {"id": "cotype-pro-vl-32b", "name": "Cotype Pro VL 32B"},
    {"id": "qwen3-vl-30b-a3b-instruct", "name": "Qwen3 VL 30B"},
    {"id": "qwen2.5-vl-72b", "name": "Qwen2.5 VL 72B"},
    {"id": "qwen2.5-vl", "name": "Qwen2.5 VL"},
    # ASR
    {"id": "whisper-turbo-local", "name": "Whisper Turbo"},
    {"id": "whisper-medium", "name": "Whisper Medium"},
    # Image gen
    {"id": "qwen-image", "name": "Qwen Image"},
    {"id": "qwen-image-lightning", "name": "Qwen Image Lightning (fast)"},
]

# ── Pydantic models ───────────────────────────────────────────────────────────

class ChatMessage(BaseModel):
    role: str
    content: str | list | None = None
    model_config = {"extra": "ignore"}


class ChatFeatures(BaseModel):
    deep_research: bool = False
    web_search: bool = False
    image_generation: bool = False
    model_config = {"extra": "ignore"}


class ChatCompletionRequest(BaseModel):
    model: str
    messages: list[ChatMessage]
    stream: bool = False
    features: ChatFeatures | None = None
    # OpenWebUI sends attached files/notes here
    files: list[dict] | None = None
    model_config = {"extra": "ignore"}


# ── Auth ──────────────────────────────────────────────────────────────────────

def _expected_api_key() -> str:
    key = getattr(settings, "openwebui_api_key", "")
    return key if key else settings.mws_gpt_api_key


def _verify_api_key(authorization: str | None) -> None:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization header",
        )
    token = authorization[len("Bearer "):]
    if token != _expected_api_key():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )


# ── User resolution ───────────────────────────────────────────────────────────

async def _get_or_create_service_user(db: AsyncSession) -> User:
    result = await db.execute(
        select(User).where(User.email == _SERVICE_USER_EMAIL)
    )
    user = result.scalar_one_or_none()
    if user is None:
        user = User(
            email=_SERVICE_USER_EMAIL,
            username=_SERVICE_USER_USERNAME,
            hashed_password=hash_password(uuid.uuid4().hex),
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        logger.info("openwebui_service_user_created", user_id=user.id)
    return user


async def _resolve_user(email: str | None, db: AsyncSession) -> User:
    if email:
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if user:
            return user
    return await _get_or_create_service_user(db)


# ── Message / content helpers ─────────────────────────────────────────────────

def _extract_last_user_text(messages: list[ChatMessage]) -> str:
    for msg in reversed(messages):
        if msg.role == "user":
            if isinstance(msg.content, str):
                return msg.content
            if isinstance(msg.content, list):
                for part in msg.content:
                    if isinstance(part, dict) and part.get("type") == "text":
                        return part.get("text", "")
    return ""


def _has_image_in_messages(messages: list[ChatMessage]) -> bool:
    """Return True if any message contains an image_url content part."""
    for msg in messages:
        if isinstance(msg.content, list):
            for part in msg.content:
                if isinstance(part, dict) and part.get("type") == "image_url":
                    return True
    return False


def _to_dicts(messages: list[ChatMessage]) -> list[dict]:
    result = []
    for m in messages:
        content = m.content if m.content is not None else ""
        result.append({"role": m.role, "content": content})
    return result


def _inject_memory(messages: list[dict], memory_context: str) -> list[dict]:
    if not memory_context:
        return messages
    msgs = list(messages)
    if msgs and msgs[0]["role"] == "system":
        existing = msgs[0].get("content") or ""
        msgs[0] = {"role": "system", "content": f"{existing}\n\n{memory_context}"}
    else:
        msgs.insert(0, {"role": "system", "content": memory_context})
    return msgs


def _inject_extra_context(messages: list[dict], extra: str) -> list[dict]:
    """Append extra context to the last user message."""
    if not extra:
        return messages
    msgs = list(messages)
    for i in range(len(msgs) - 1, -1, -1):
        if msgs[i]["role"] == "user":
            original = msgs[i].get("content") or ""
            if isinstance(original, list):
                original = list(original) + [
                    {"type": "text", "text": f"\n\n[Context]:\n{extra}"}
                ]
            else:
                original = f"{original}\n\n[Context]:\n{extra}"
            msgs[i] = {**msgs[i], "content": original}
            break
    return msgs


def _extract_files_context(files: list[dict] | None) -> str:
    """
    Extract readable content from OpenWebUI files/notes attached to the message.
    Handles types: 'note', 'doc', 'text', 'collection', 'chat'.
    """
    if not files:
        return ""

    parts = []
    for f in files:
        ftype = f.get("type", "")
        name = f.get("name") or f.get("title") or "Attachment"

        # Notes: content is stored directly in the object
        if ftype == "note":
            content = f.get("data", {}).get("content") or f.get("content") or ""
            if content:
                parts.append(f"[Note: {name}]\n{content}")

        # Documents / text files: may have extracted text
        elif ftype in ("doc", "text", "file"):
            content = (
                f.get("data", {}).get("content")
                or f.get("content")
                or f.get("extracted_content")
                or ""
            )
            if content:
                parts.append(f"[File: {name}]\n{content[:3000]}")

        # Collection (knowledge base) snippets
        elif ftype == "collection":
            docs = f.get("docs") or []
            snippets = [d.get("content", "") for d in docs if d.get("content")]
            if snippets:
                parts.append(f"[Knowledge: {name}]\n" + "\n---\n".join(snippets[:5]))

        # Chat history attachment
        elif ftype == "chat":
            msgs = f.get("data", {}).get("messages") or []
            if msgs:
                lines = [f"{m.get('role','?')}: {m.get('content','')}" for m in msgs[-10:]]
                parts.append(f"[Chat: {name}]\n" + "\n".join(lines))

    return "\n\n".join(parts)


# ── Extra context fetching (search / web) ─────────────────────────────────────

async def _fetch_extra_context(request_type: RequestType, last_msg: str) -> str:
    if request_type == RequestType.WEB_PARSE:
        urls = _URL_PATTERN.findall(last_msg)
        if urls:
            svc = WebParserService()
            parts = []
            for url in urls[:2]:
                text = await svc.fetch_text(url)
                if text:
                    parts.append(f"[{url}]\n{text}")
            return "\n\n".join(parts)

    elif request_type == RequestType.SEARCH:
        svc = SearchService()
        results = await svc.search(last_msg, max_results=3)
        if results:
            lines = [
                f"- {r['title']}: {r['snippet']} ({r['url']})"
                for r in results
            ]
            return "Web search results:\n" + "\n".join(lines)

    return ""


# ── OpenAI SSE helpers ────────────────────────────────────────────────────────

def _chunk_sse(content: str, model: str, finish_reason: str | None = None) -> str:
    payload = {
        "id": f"chatcmpl-{uuid.uuid4().hex}",
        "object": "chat.completion.chunk",
        "created": int(time.time()),
        "model": model,
        "choices": [
            {
                "index": 0,
                "delta": {"content": content} if content else {},
                "finish_reason": finish_reason,
            }
        ],
    }
    return f"data: {json.dumps(payload)}\n\n"


def _done_sse() -> str:
    return "data: [DONE]\n\n"


def _full_response(content: str, model: str) -> dict:
    return {
        "id": f"chatcmpl-{uuid.uuid4().hex}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": model,
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": content},
                "finish_reason": "stop",
            }
        ],
        "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
    }


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("/models")
async def list_models():
    """No auth required — OpenWebUI calls this at startup."""
    ts = int(time.time())
    return {
        "object": "list",
        "data": [
            {"id": m["id"], "object": "model", "created": ts, "owned_by": "mws-gpt"}
            for m in _MODELS
        ],
    }


@router.post("/chat/completions")
async def chat_completions(
    body: ChatCompletionRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    x_openwebui_user_email: str | None = Header(default=None),
):
    _verify_api_key(request.headers.get("authorization"))

    # Resolve user for memory context
    user = await _resolve_user(x_openwebui_user_email, db)

    # Detect content type
    last_msg = _extract_last_user_text(body.messages)
    has_image = _has_image_in_messages(body.messages)
    features = body.features or ChatFeatures()

    # ── Image generation (web UI toggle or explicit model) ────────────────────
    image_gen_requested = (
        features.image_generation
        or body.model in ("qwen-image", "qwen-image-lightning")
        or detect_request_type(last_msg) == RequestType.IMAGE_GENERATION
    )
    if image_gen_requested:
        img_model = body.model if body.model in ("qwen-image", "qwen-image-lightning") else settings.model_image_gen
        try:
            image_url = await ImageService().generate(last_msg)
            img_content = f"![Generated image]({image_url})"
        except Exception as exc:
            logger.error("openai_compat_image_gen_error", error=str(exc))
            img_content = "Не удалось сгенерировать изображение. Попробуйте ещё раз."
        if body.stream:
            _is_arena_img = body.model in ("", "auto", "arena")
            async def _img_stream() -> AsyncGenerator[str, None]:
                if _is_arena_img:
                    yield f"data: {json.dumps({'selected_model_id': img_model})}\n\n"
                yield _chunk_sse(img_content, img_model)
                yield _chunk_sse("", img_model, finish_reason="stop")
                yield _done_sse()
            return StreamingResponse(
                _img_stream(),
                media_type="text/event-stream",
                headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
            )
        return _full_response(img_content, img_model)

    # ── LLM-based model routing ───────────────────────────────────────────────
    _ARENA_IDS = {"", "auto", "arena"}
    is_arena = body.model in _ARENA_IDS

    if is_arena:
        try:
            model = await model_selector_service.select_model(last_msg, has_image=has_image)
        except Exception as exc:
            logger.warning("arena_selector_failed", error=str(exc))
            model = settings.model_text
    else:
        model = body.model

    # If image in content → force VLM regardless of selected model
    if has_image:
        model = settings.model_vlm

    # ── Build messages for ChatService ────────────────────────────────────────
    msgs = _to_dicts(body.messages)

    # Inject user memories into system prompt
    try:
        memory_ctx = await MemoryService(db).get_context_string(user.id)
        msgs = _inject_memory(msgs, memory_ctx)
    except Exception as exc:
        logger.warning("openai_compat_memory_fetch_failed", error=str(exc))

    # Inject attached files / notes content
    try:
        files_ctx = _extract_files_context(body.files)
        if files_ctx:
            msgs = _inject_extra_context(msgs, f"[Attached files / notes]:\n{files_ctx}")
    except Exception as exc:
        logger.warning("openai_compat_files_ctx_failed", error=str(exc))

    # ── Deep Research ─────────────────────────────────────────────────────────
    if features.deep_research:
        try:
            research_ctx = await deep_research_service.run(last_msg)
            if research_ctx:
                msgs = _inject_extra_context(msgs, research_ctx)
        except Exception as exc:
            logger.warning("openai_compat_deep_research_failed", error=str(exc))

    # ── Regular search / web parse (when not deep research) ───────────────────
    elif not has_image:
        try:
            request_type = detect_request_type(last_msg)
            extra = await _fetch_extra_context(request_type, last_msg)
            msgs = _inject_extra_context(msgs, extra)
        except Exception as exc:
            logger.warning("openai_compat_extra_context_failed", error=str(exc))

    # ── Streaming response ────────────────────────────────────────────────────
    if body.stream:
        async def _generate() -> AsyncGenerator[str, None]:
            chat_svc = ChatService()
            full_response = ""
            # Arena mode: tell the frontend which model was selected before content starts
            if is_arena:
                yield f"data: {json.dumps({'selected_model_id': model})}\n\n"
            try:
                async for raw in chat_svc.stream(messages=msgs, model=model):
                    parsed = json.loads(raw)
                    if "error" in parsed:
                        err = parsed["error"]
                        if isinstance(err, dict):
                            raw_msg = err.get("message") or err.get("detail") or ""
                        else:
                            raw_msg = str(err)
                        if "500" in raw_msg or "InternalServerError" in raw_msg or "unexpected" in raw_msg.lower():
                            friendly = "Сервер временно недоступен. Попробуйте ещё раз."
                        elif "401" in raw_msg or "access" in raw_msg.lower() or "not allowed" in raw_msg.lower():
                            friendly = "Нет доступа к модели. Обратитесь к администратору."
                        elif "429" in raw_msg or "rate" in raw_msg.lower():
                            friendly = "Слишком много запросов. Подождите немного и повторите."
                        else:
                            friendly = f"Ошибка: {raw_msg[:200]}" if raw_msg else "Произошла ошибка. Попробуйте ещё раз."
                        yield _chunk_sse(friendly, model, finish_reason="stop")
                        yield _done_sse()
                        return
                    chunk_content = parsed.get("content", "")
                    if chunk_content:
                        full_response += chunk_content
                        yield _chunk_sse(chunk_content, model)
                    # "thinking" chunks are silently dropped — no display in OpenWebUI

                yield _chunk_sse("", model, finish_reason="stop")
                yield _done_sse()

            except Exception as exc:
                logger.error("openai_compat_stream_error", error=str(exc))
                yield _chunk_sse(f"Stream error: {exc}", model, finish_reason="stop")
                yield _done_sse()
            finally:
                if full_response:
                    try:
                        await MemoryManager(db).maybe_extract_and_save(
                            user.id, last_msg, full_response
                        )
                    except Exception:
                        pass

        return StreamingResponse(
            _generate(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "X-Accel-Buffering": "no",
            },
        )

    # ── Non-streaming response ────────────────────────────────────────────────
    chat_svc = ChatService()
    content, used_model = await chat_svc.complete(messages=msgs, model=model)

    try:
        await MemoryManager(db).maybe_extract_and_save(user.id, last_msg, content)
    except Exception:
        pass

    return _full_response(content, used_model)
