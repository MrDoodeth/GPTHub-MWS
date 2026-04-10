from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user, get_db
from app.models.user import User
from app.services.memory_service import MemoryService

router = APIRouter()


class MemoryItem(BaseModel):
    id: str
    content: str
    category: str
    created_at: str


class CreateMemoryRequest(BaseModel):
    content: str
    category: str = "fact"


@router.get("/", response_model=list[MemoryItem])
async def list_memories(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    svc = MemoryService(db)
    items = await svc.list_for_user(user.id)
    return [MemoryItem(id=m.id, content=m.content, category=m.category, created_at=m.created_at.isoformat()) for m in items]


@router.post("/", response_model=MemoryItem, status_code=201)
async def create_memory(
    body: CreateMemoryRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    svc = MemoryService(db)
    m = await svc.create(user_id=user.id, content=body.content, category=body.category)
    return MemoryItem(id=m.id, content=m.content, category=m.category, created_at=m.created_at.isoformat())


@router.delete("/{memory_id}", status_code=204)
async def delete_memory(
    memory_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    svc = MemoryService(db)
    await svc.delete(memory_id=memory_id, user_id=user.id)
