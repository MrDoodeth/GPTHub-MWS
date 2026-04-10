# Architecture

## Overview

GPTHub is a unified AI workspace built as a modular monorepo. A React frontend talks to a FastAPI backend that orchestrates all AI interactions through MWS GPT (OpenAI-compatible API).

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

| Request type | Trigger | MWS GPT model |
|---|---|---|
| Text | Default | `MODEL_TEXT` (env) |
| Image analysis | Has image attachment | `MODEL_VLM` |
| Audio STT | Has audio | `MODEL_ASR` |
| Image generation | Message matches gen pattern | `MODEL_IMAGE_GEN` |
| File Q&A | Has file IDs | `MODEL_TEXT` + RAG context |
| Web parse | Message contains URL | `MODEL_TEXT` + fetched page |
| Search | Matches search pattern | `MODEL_TEXT` + search results |

## Memory

Long-term memory is stored in PostgreSQL (`memories` table). On each turn:
1. `MemoryService.get_context_string()` prepends remembered facts to the system prompt.
2. `MemoryManager.maybe_extract_and_save()` checks if the user message contains a personal fact worth storing.
