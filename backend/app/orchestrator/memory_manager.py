"""Decides whether to extract and persist new facts from a conversation turn."""
import re

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.memory_service import MemoryService
from app.services.mws_gpt_client import get_client
from app.config import settings

# Simple heuristic: if the assistant response contains personal user facts, save them
_FACT_TRIGGER_PATTERNS = re.compile(
    r"\b(my name is|I am|I work|I live|I prefer|I like|I hate|меня зовут|я работаю|я живу)\b",
    re.IGNORECASE,
)


class MemoryManager:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def maybe_extract_and_save(
        self, user_id: str, user_message: str, assistant_response: str
    ) -> None:
        """Lightweight extraction: ask the LLM if there's a memorable fact in the exchange."""
        if not _FACT_TRIGGER_PATTERNS.search(user_message):
            return

        client = get_client()
        try:
            resp = await client.chat.completions.create(
                model=settings.model_text,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Extract a short, memorable fact about the user from the message below. "
                            "Return ONLY the fact in one sentence, or 'NONE' if there is nothing worth remembering."
                        ),
                    },
                    {"role": "user", "content": user_message},
                ],
                max_tokens=80,
            )
            fact = resp.choices[0].message.content or "NONE"
            fact = fact.strip()
            if fact and fact.upper() != "NONE":
                svc = MemoryService(self.db)
                await svc.create(user_id=user_id, content=fact, category="fact")
        except Exception:
            pass  # memory extraction is non-critical
