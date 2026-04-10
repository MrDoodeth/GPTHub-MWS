"""Assembles the messages array sent to the model from all context sources."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.message import Message


SYSTEM_PROMPT = """You are GPTHub, a helpful AI assistant that can handle text, voice, images, files, and web content.
Be concise, accurate, and helpful. If you have memory about the user, use it naturally in your responses."""


class ContextManager:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def build_messages(
        self,
        chat_id: str | None,
        user_message: str,
        memory_context: str = "",
        rag_context: str = "",
        extra_context: str = "",
    ) -> list[dict]:
        system_content = SYSTEM_PROMPT
        if memory_context:
            system_content += f"\n\n{memory_context}"

        messages: list[dict] = [{"role": "system", "content": system_content}]

        # Load chat history
        if chat_id:
            result = await self.db.execute(
                select(Message)
                .where(Message.chat_id == chat_id)
                .order_by(Message.created_at)
                .limit(20)  # last 20 messages for context window
            )
            for msg in result.scalars().all():
                messages.append({"role": msg.role, "content": msg.content})

        # Augment current user message with retrieved context
        augmented = user_message
        if rag_context:
            augmented = f"{user_message}\n\n[Relevant context from files]:\n{rag_context}"
        if extra_context:
            augmented = f"{augmented}\n\n[Additional context]:\n{extra_context}"

        messages.append({"role": "user", "content": augmented})
        return messages
