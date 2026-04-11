from typing import AsyncGenerator

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.dependencies import get_current_user, get_db
from app.models.user import User
from app.models.chat import Chat
from app.models.message import Message
from app.orchestrator.request_orchestrator import RequestOrchestrator
from app.core.exceptions import NotFoundError

router = APIRouter()


class ChatRequest(BaseModel):
    chat_id: str | None = None
    message: str
    model: str | None = None
    file_ids: list[str] = []
    image_urls: list[str] = []
    enable_thinking: bool = False


class ChatResponse(BaseModel):
    chat_id: str
    message_id: str
    content: str
    model: str


class ChatListItem(BaseModel):
    id: str
    title: str
    updated_at: str


@router.get("/", response_model=list[ChatListItem])
async def list_chats(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Chat).where(Chat.user_id == user.id).order_by(Chat.updated_at.desc())
    )
    chats = result.scalars().all()
    return [ChatListItem(id=c.id, title=c.title, updated_at=c.updated_at.isoformat()) for c in chats]


@router.post("/stream")
async def chat_stream(
    body: ChatRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """SSE streaming endpoint. Returns text/event-stream."""
    orchestrator = RequestOrchestrator(db=db)

    async def event_generator() -> AsyncGenerator[str, None]:
        try:
            async for chunk in orchestrator.handle_stream(
                user=user,
                chat_id=body.chat_id,
                message=body.message,
                model=body.model,
                file_ids=body.file_ids,
                image_urls=body.image_urls,
                enable_thinking=body.enable_thinking,
            ):
                yield f"data: {chunk}\n\n"
        except Exception as exc:
            import json as _json
            yield f"data: {_json.dumps({'error': str(exc)})}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.post("/", response_model=ChatResponse)
async def chat(
    body: ChatRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Non-streaming chat (collects full response)."""
    orchestrator = RequestOrchestrator(db=db)
    result = await orchestrator.handle(
        user=user,
        chat_id=body.chat_id,
        message=body.message,
        model=body.model,
        file_ids=body.file_ids,
        image_urls=body.image_urls,
    )
    return ChatResponse(**result)


@router.get("/{chat_id}/messages")
async def get_messages(
    chat_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    chat = await db.get(Chat, chat_id)
    if not chat or chat.user_id != user.id:
        raise NotFoundError("Chat not found")

    result = await db.execute(
        select(Message).where(Message.chat_id == chat_id).order_by(Message.created_at)
    )
    messages = result.scalars().all()
    return [
        {"id": m.id, "role": m.role, "content": m.content, "model": m.model, "created_at": m.created_at.isoformat()}
        for m in messages
    ]


@router.delete("/{chat_id}", status_code=204)
async def delete_chat(
    chat_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    chat = await db.get(Chat, chat_id)
    if not chat or chat.user_id != user.id:
        raise NotFoundError("Chat not found")
    await db.delete(chat)
    await db.commit()


class ChatUpdateRequest(BaseModel):
    title: str


@router.patch("/{chat_id}")
async def rename_chat(
    chat_id: str,
    body: ChatUpdateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    chat = await db.get(Chat, chat_id)
    if not chat or chat.user_id != user.id:
        raise NotFoundError("Chat not found")
    chat.title = body.title.strip()[:100]
    await db.commit()
    return {"id": chat.id, "title": chat.title}


@router.post("/{chat_id}/generate-title")
async def generate_chat_title(
    chat_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from app.services.mws_gpt_client import get_client
    from app.config import settings

    chat = await db.get(Chat, chat_id)
    if not chat or chat.user_id != user.id:
        raise NotFoundError("Chat not found")

    result = await db.execute(
        select(Message)
        .where(Message.chat_id == chat_id, Message.role == "user")
        .order_by(Message.created_at)
        .limit(1)
    )
    first_msg = result.scalar_one_or_none()
    if not first_msg:
        return {"title": chat.title}

    try:
        client = get_client()
        response = await client.chat.completions.create(
            model=settings.model_text,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Generate a concise 3-6 word chat title based on the user message. "
                        "Reply with ONLY the title, no quotes, no punctuation at the end."
                    ),
                },
                {"role": "user", "content": first_msg.content[:500]},
            ],
            max_tokens=20,
            stream=False,
        )
        title = (response.choices[0].message.content or "").strip()[:80]
        if title:
            chat.title = title
            await db.commit()
    except Exception:
        title = chat.title

    return {"title": chat.title}
