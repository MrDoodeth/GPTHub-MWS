"""Singleton wrapper around the MWS GPT API (OpenAI-compatible)."""
from openai import AsyncOpenAI

from app.config import settings

_client: AsyncOpenAI | None = None


def get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(
            api_key=settings.mws_gpt_api_key,
            base_url=settings.mws_gpt_base_url,
        )
    return _client
