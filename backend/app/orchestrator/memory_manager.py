"""Decides whether to extract and persist new facts from a conversation turn."""
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.memory_service import MemoryService
from app.services.mws_gpt_client import get_client
from app.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class MemoryManager:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def maybe_extract_and_save(
        self, user_id: str, user_message: str, assistant_response: str
    ) -> None:
        """Extract a memorable user fact from every conversation turn and persist it."""
        svc = MemoryService(self.db)
        existing = await svc.get_all_contents(user_id)

        existing_block = (
            "\n".join(f"- {c}" for c in existing)
            if existing
            else "(none yet)"
        )

        system_prompt = (
            "You are a memory extractor. Your job is to find ONE short, specific fact "
            "about the user from the conversation snippet below.\n\n"
            "Rules:\n"
            "1. Extract facts about the USER only (name, job, location, preferences, skills, goals).\n"
            "2. If the fact is already in 'Known facts', reply with exactly: NONE\n"
            "3. If there is no memorable user fact in the exchange, reply with exactly: NONE\n"
            "4. Otherwise reply with ONE sentence describing the fact. No preamble.\n\n"
            f"Known facts:\n{existing_block}"
        )

        conversation_text = (
            f"User: {user_message}\n"
            f"Assistant: {assistant_response}"
        )

        client = get_client()
        try:
            resp = await client.chat.completions.create(
                model=settings.model_router,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": conversation_text},
                ],
                max_tokens=80,
            )
            fact = (resp.choices[0].message.content or "").strip()
            if fact and fact.upper() != "NONE":
                await svc.create(user_id=user_id, content=fact, category="fact")
                logger.info("memory_fact_saved", user_id=user_id, fact=fact)
        except Exception as exc:
            logger.warning("memory_extraction_failed", user_id=user_id, error=str(exc))
