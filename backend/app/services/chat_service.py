"""Core chat service — sends messages to MWS GPT and streams or collects the response."""
import json
from typing import AsyncGenerator

from app.services.mws_gpt_client import get_client
from app.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class ChatService:
    async def stream(
        self,
        messages: list[dict],
        model: str | None = None,
    ) -> AsyncGenerator[str, None]:
        client = get_client()
        model = model or settings.model_text
        try:
            stream = await client.chat.completions.create(
                model=model,
                messages=messages,
                stream=True,
            )
            async for chunk in stream:
                delta = chunk.choices[0].delta.content
                if delta:
                    yield json.dumps({"content": delta, "model": model})
        except Exception as exc:
            logger.error("chat_stream_error", error=str(exc))
            yield json.dumps({"error": str(exc)})

    async def complete(
        self,
        messages: list[dict],
        model: str | None = None,
    ) -> tuple[str, str]:
        """Returns (content, model_used)."""
        client = get_client()
        model = model or settings.model_text
        response = await client.chat.completions.create(
            model=model,
            messages=messages,
            stream=False,
        )
        content = response.choices[0].message.content or ""
        return content, model
