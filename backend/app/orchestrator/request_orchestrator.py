"""Main orchestration layer — routes requests, assembles context, calls services."""
import json
import re
import uuid
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.user import User
from app.models.chat import Chat
from app.models.message import Message
from app.models.file import File
from app.services.router_service import detect_request_type, RequestType
from app.orchestrator.model_router import get_model_for_type
from app.orchestrator.context_manager import ContextManager
from app.orchestrator.memory_manager import MemoryManager
from app.services.chat_service import ChatService
from app.services.image_service import ImageService
from app.services.search_service import SearchService
from app.services.web_parser_service import WebParserService
from app.services.memory_service import MemoryService
from app.services.file_service import FileService
from app.rag.retriever import Retriever
from app.core.logging import get_logger

logger = get_logger(__name__)

_URL_RE = re.compile(r"https?://\S+")


class RequestOrchestrator:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _get_or_create_chat(self, user_id: str, chat_id: str | None) -> Chat:
        if chat_id:
            chat = await self.db.get(Chat, chat_id)
            if chat and chat.user_id == user_id:
                return chat
        chat = Chat(user_id=user_id, title="New Chat")
        self.db.add(chat)
        await self.db.commit()
        await self.db.refresh(chat)
        return chat

    async def _save_messages(
        self, chat_id: str, user_content: str, assistant_content: str, model: str
    ) -> tuple[str, str]:
        user_msg = Message(chat_id=chat_id, role="user", content=user_content)
        asst_msg = Message(chat_id=chat_id, role="assistant", content=assistant_content, model=model)
        self.db.add_all([user_msg, asst_msg])
        await self.db.commit()
        return user_msg.id, asst_msg.id

    async def _build_extra_context(
        self,
        request_type: RequestType,
        message: str,
        file_ids: list[str],
        image_urls: list[str],
        user_id: str,
    ) -> tuple[str, str]:
        """Returns (extra_context_text, rag_context_text)."""
        extra = ""
        rag = ""

        # Always fetch URLs found in the message
        urls = _URL_RE.findall(message)
        if urls:
            svc = WebParserService()
            texts = []
            for url in urls[:2]:
                text = await svc.fetch_text(url)
                if text:
                    texts.append(f"[{url}]\n{text}")
            extra = "\n\n".join(texts)

        if request_type == RequestType.SEARCH:
            svc = SearchService()
            results = await svc.search(message, max_results=3)
            if results:
                lines = [f"- {r['title']}: {r['snippet']} ({r['url']})" for r in results]
                search_ctx = "Web search results:\n" + "\n".join(lines)
                extra = f"{extra}\n\n{search_ctx}".strip() if extra else search_ctx

        if request_type in (RequestType.FILE_QA, RequestType.TEXT) and file_ids:
            retriever = Retriever()
            rag = await retriever.retrieve(query=message, file_ids=file_ids, user_id=user_id)

        return extra, rag

    async def handle(
        self,
        user: User,
        chat_id: str | None,
        message: str,
        model: str | None,
        file_ids: list[str],
        image_urls: list[str],
    ) -> dict:
        chat = await self._get_or_create_chat(user.id, chat_id)

        request_type = detect_request_type(
            message, has_image=bool(image_urls), has_file=bool(file_ids)
        )
        selected_model = get_model_for_type(request_type, override=model)

        # Handle image generation separately
        if request_type == RequestType.IMAGE_GENERATION:
            svc = ImageService()
            image_url = await svc.generate(message)
            content = f"![Generated image]({image_url})" if image_url else "Image generation failed."
            user_id, msg_id = await self._save_messages(chat.id, message, content, selected_model)
            return {"chat_id": chat.id, "message_id": msg_id, "content": content, "model": selected_model}

        memory_svc = MemoryService(self.db)
        memory_context = await memory_svc.get_context_string(user.id)

        extra_context, rag_context = await self._build_extra_context(
            request_type, message, file_ids, image_urls, user.id
        )

        ctx_mgr = ContextManager(self.db)
        messages = await ctx_mgr.build_messages(
            chat_id=chat.id,
            user_message=message,
            memory_context=memory_context,
            rag_context=rag_context,
            extra_context=extra_context,
            image_urls=image_urls,
        )

        chat_svc = ChatService()
        content, used_model = await chat_svc.complete(messages=messages, model=selected_model)

        _, msg_id = await self._save_messages(chat.id, message, content, used_model)

        # Background memory extraction (fire-and-forget)
        mem_mgr = MemoryManager(self.db)
        await mem_mgr.maybe_extract_and_save(user.id, message, content)

        return {"chat_id": chat.id, "message_id": msg_id, "content": content, "model": used_model}

    async def handle_stream(
        self,
        user: User,
        chat_id: str | None,
        message: str,
        model: str | None,
        file_ids: list[str],
        image_urls: list[str],
        enable_thinking: bool = False,
    ) -> AsyncGenerator[str, None]:
        chat = await self._get_or_create_chat(user.id, chat_id)

        request_type = detect_request_type(
            message, has_image=bool(image_urls), has_file=bool(file_ids)
        )
        selected_model = get_model_for_type(request_type, override=model)

        # First chunk: send chat_id so frontend can update state
        yield json.dumps({"chat_id": chat.id, "model": selected_model})

        memory_svc = MemoryService(self.db)
        memory_context = await memory_svc.get_context_string(user.id)
        extra_context, rag_context = await self._build_extra_context(
            request_type, message, file_ids, image_urls, user.id
        )

        ctx_mgr = ContextManager(self.db)
        messages_list = await ctx_mgr.build_messages(
            chat_id=chat.id,
            user_message=message,
            memory_context=memory_context,
            rag_context=rag_context,
            extra_context=extra_context,
            image_urls=image_urls,
        )

        # Save user message immediately
        user_msg = Message(chat_id=chat.id, role="user", content=message)
        self.db.add(user_msg)
        await self.db.commit()

        chat_svc = ChatService()
        full_response = ""
        async for chunk in chat_svc.stream(messages=messages_list, model=selected_model, enable_thinking=enable_thinking):
            full_response_chunk = json.loads(chunk)
            # Only accumulate content chunks; thinking chunks have no "content" key
            full_response += full_response_chunk.get("content", "")
            yield chunk

        # Persist assistant message
        asst_msg = Message(chat_id=chat.id, role="assistant", content=full_response, model=selected_model)
        self.db.add(asst_msg)
        await self.db.commit()

        mem_mgr = MemoryManager(self.db)
        await mem_mgr.maybe_extract_and_save(user.id, message, full_response)
