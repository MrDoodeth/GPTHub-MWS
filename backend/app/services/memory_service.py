from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.memory import Memory
from app.core.exceptions import NotFoundError


class MemoryService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_for_user(self, user_id: str) -> list[Memory]:
        result = await self.db.execute(
            select(Memory).where(Memory.user_id == user_id).order_by(Memory.created_at.desc())
        )
        return result.scalars().all()

    async def create(self, user_id: str, content: str, category: str = "fact") -> Memory:
        m = Memory(user_id=user_id, content=content, category=category)
        self.db.add(m)
        await self.db.commit()
        await self.db.refresh(m)
        return m

    async def delete(self, memory_id: str, user_id: str) -> None:
        m = await self.db.get(Memory, memory_id)
        if not m or m.user_id != user_id:
            raise NotFoundError("Memory not found")
        await self.db.delete(m)
        await self.db.commit()

    async def get_context_string(self, user_id: str, limit: int = 20) -> str:
        memories = await self.list_for_user(user_id)
        if not memories:
            return ""
        lines = [f"- [{m.category}] {m.content}" for m in memories[:limit]]
        return "User memory:\n" + "\n".join(lines)

    async def get_all_contents(self, user_id: str) -> list[str]:
        """Return flat list of existing memory content strings for deduplication."""
        memories = await self.list_for_user(user_id)
        return [m.content for m in memories]
