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
        enable_thinking: bool = False,
    ) -> AsyncGenerator[str, None]:
        client = get_client()
        model = model or settings.model_text
        try:
            stream = await client.chat.completions.create(
                model=model,
                messages=messages,
                stream=True,
            )
            if not enable_thinking:
                async for chunk in stream:
                    delta = chunk.choices[0].delta.content
                    if delta:
                        yield json.dumps({"content": delta, "model": model})
            else:
                OPEN_TAG = "<think>"
                CLOSE_TAG = "</think>"
                # Keep enough chars in buffer to detect partial tag at chunk boundary
                SAFE_MARGIN = max(len(OPEN_TAG), len(CLOSE_TAG)) - 1  # 7

                raw_buffer = ""
                in_thinking = False
                thinking_buffer = ""

                async for chunk in stream:
                    delta = chunk.choices[0].delta.content
                    if not delta:
                        continue
                    raw_buffer += delta

                    while raw_buffer:
                        if not in_thinking:
                            idx = raw_buffer.find(OPEN_TAG)
                            if idx != -1:
                                before = raw_buffer[:idx]
                                if before:
                                    yield json.dumps({"content": before, "model": model})
                                raw_buffer = raw_buffer[idx + len(OPEN_TAG):]
                                in_thinking = True
                            else:
                                safe_end = len(raw_buffer) - SAFE_MARGIN
                                if safe_end > 0:
                                    yield json.dumps({"content": raw_buffer[:safe_end], "model": model})
                                    raw_buffer = raw_buffer[safe_end:]
                                break
                        else:
                            idx = raw_buffer.find(CLOSE_TAG)
                            if idx != -1:
                                thinking_buffer += raw_buffer[:idx]
                                raw_buffer = raw_buffer[idx + len(CLOSE_TAG):]
                                yield json.dumps({"thinking": thinking_buffer.strip(), "model": model})
                                in_thinking = False
                                thinking_buffer = ""
                            else:
                                thinking_buffer += raw_buffer
                                raw_buffer = ""
                                break

                # Flush remaining buffer
                if raw_buffer:
                    yield json.dumps({"content": raw_buffer, "model": model})
                if in_thinking and thinking_buffer:
                    # Unclosed <think> tag — emit whatever was accumulated
                    yield json.dumps({"thinking": thinking_buffer.strip(), "model": model})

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
