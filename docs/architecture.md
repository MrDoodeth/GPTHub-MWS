# Architecture

## Overview

GPTHub is a unified AI workspace built as a modular monorepo. A React frontend talks to a FastAPI backend that orchestrates all AI interactions through the MWS GPT API (`https://api.gpt.mws.ru/v1/`, OpenAI-compatible).

## Request flow

```
User action (text / voice / file / image / link)
  └─► Frontend (React + Zustand)
        └─► POST /api/v1/chat/stream   (SSE)
              └─► RequestOrchestrator
                    ├─ RouterService.detect_request_type()
                    ├─ ModelRouter.get_model_for_type()
                    ├─ MemoryService.get_context_string()
                    ├─ [optional] RAG pipeline (Retriever → ChromaDB)
                    ├─ [optional] WebParserService / SearchService
                    ├─ ContextManager.build_messages()
                    └─► ChatService.stream() → MWS GPT API
```

## Layers

| Layer | Path | Responsibility |
|---|---|---|
| API | `backend/app/api/v1/` | HTTP routing, request/response schemas, auth |
| Orchestrator | `backend/app/orchestrator/` | Request type detection, model selection, context assembly |
| Services | `backend/app/services/` | Domain logic, external API calls |
| RAG | `backend/app/rag/` | Chunking, embedding, vector search |
| Processors | `backend/app/processors/` | Input normalization and validation |
| DB | PostgreSQL via SQLAlchemy async | Users, chats, messages, memory, file metadata |
| Vector | ChromaDB | File chunk embeddings for RAG |
| Cache | Redis | Sessions, future caching |
| Files | MinIO | Raw uploaded files |

## Model routing

All models are served exclusively through MWS GPT API.

| Request type | Trigger | MWS GPT model |
|---|---|---|
| Text | Default | `MODEL_TEXT` (env) |
| Image analysis | Has image attachment | `MODEL_VLM` |
| Audio STT | Has audio | `MODEL_ASR` |
| Image generation | Message matches gen pattern | `MODEL_IMAGE_GEN` |
| File Q&A | Has file IDs | `MODEL_TEXT` + RAG context |
| Web parse | Message contains URL | `MODEL_TEXT` + fetched page |
| Search | Matches search pattern | `MODEL_TEXT` + search results |
| Embeddings | RAG pipeline | `MODEL_EMBEDDING` |

## Memory

Long-term memory is stored in PostgreSQL (`memories` table). On each turn:
1. `MemoryService.get_context_string()` prepends remembered facts to the system prompt.
2. `MemoryManager.maybe_extract_and_save()` checks if the user message contains a personal fact worth storing.

## Key subsystems

**Chat service** — streaming responses, multi-model support, dialogue history management.

**Memory service** — persists user facts across sessions; context is prepended to every system prompt.

**Search service** — web search via Yandex/Google APIs; results fed into the prompt as context.

**File service** — upload, storage (MinIO), text extraction, preparation for RAG.

**Voice service** — audio recording → ASR transcription → TTS playback.

**Image service** — upload, preview, generation, and VLM-based analysis.

**RAG layer** — chunker → embedder (bge-m3 via MWS) → ChromaDB vector store → retriever → context injection.

**Orchestrator** — selects model and service, assembles context from all sources, returns the final response.

## Tech stack

| Layer | Stack |
|---|---|
| Frontend | React 18, TypeScript, Zustand, Axios, Web Speech API |
| Backend | FastAPI 0.100+, Python 3.10+, asyncio, uvicorn |
| Database | PostgreSQL 15+, Redis 7+, ChromaDB 0.4+, MinIO |
| Infrastructure | Docker, Docker Compose, Nginx |
| External APIs | MWS GPT API (all AI), Yandex/Google Search, BeautifulSoup4 + httpx |

## Design principles

- All AI requests go through MWS GPT API — no other AI providers.
- All external integrations are isolated in `services/` and must be replaceable without touching orchestration logic.
- Frontend components must not know backend internals — all communication goes through the API layer.
- Context is a first-class concept: every response considers chat history, user memory, and any attached content.
- Async everywhere in the backend; keep the frontend minimal.
- Single `docker compose up -d` to launch the full stack.
