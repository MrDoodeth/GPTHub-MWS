# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

GPTHub — a unified AI workspace (hackathon project for True Tech Hack 2026). Built as a fork of OpenWebUI 0.8.12, it provides a single chat interface for text, voice, image, file, and web-search interactions, with automatic model routing and long-term user memory. All AI requests go through the MWS GPT API (`https://api.gpt.mws.ru/v1/`, OpenAI-compatible). The API key is stored in `.env` (see `docs/main-info.md` for reference).

## Commands

### Run everything
```bash
docker compose up -d        # start all services
docker compose down         # stop
docker compose logs -f      # tail logs
```

### Backend (FastAPI)
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload          # dev server on :8000
```

### Frontend (SvelteKit)
```bash
cd frontend
npm install
npm run dev       # dev server on :5173
npm run build     # production build
npm run lint      # ESLint + svelte-check
```

## Architecture

**Frontend** (`frontend/src/`) — SvelteKit 2.5 + Svelte 5 + TypeScript. Fork of OpenWebUI 0.8.12. File-based routing in `src/routes/`. State via Svelte writable stores in `src/lib/stores/`. API calls via 28 domain-specific modules in `src/lib/apis/`. Components in `src/lib/components/`.

**Backend** (`backend/app/`) — FastAPI orchestration hub. Full request flow:

```
User action (text / voice / file / image / link)
  └─► Frontend (SvelteKit + Svelte stores)
        └─► POST /api/v1/chat/stream   (SSE)
              └─► RequestOrchestrator
                    ├─ RouterService.detect_request_type()   # regex pattern-based
                    ├─ ModelSelectorService (LLM-based routing, secondary)
                    ├─ ModelRouter.get_model_for_type()
                    ├─ MemoryService.get_context_string()
                    ├─ [optional] RAG pipeline (Retriever → ChromaDB)
                    ├─ [optional] WebParserService / SearchService / DeepResearchService
                    ├─ ContextManager.build_messages()
                    └─► ChatService.stream() → MWS GPT API
```

**Model routing** (all models served through MWS GPT API):

| Request type | Trigger | Model env var |
|---|---|---|
| Text | Default | `MODEL_TEXT` |
| Image analysis | Has image attachment | `MODEL_VLM` |
| Audio STT | Has audio | `MODEL_ASR` |
| Image generation | Message matches gen pattern | `MODEL_IMAGE_GEN` |
| File Q&A | Has file IDs | `MODEL_TEXT` + RAG context (partial — file indexing not auto-triggered) |
| Web parse | Message contains URL | `MODEL_TEXT` + fetched page |
| Search | Matches search pattern | `MODEL_TEXT` + search results |
| Embeddings | RAG pipeline | `MODEL_EMBEDDING` (bge-m3) |

**Memory system** — long-term facts stored in PostgreSQL (`memories` table). On each turn:
1. `MemoryService.get_context_string()` prepends remembered facts to the system prompt.
2. `MemoryManager.maybe_extract_and_save()` checks if the user message contains a personal fact worth storing.

**RAG pipeline** — chunker → embedder (`bge-m3` via MWS) → ChromaDB vector store → retriever → context injection. Note: file indexing is not auto-triggered on upload — the `indexed` flag in the File model is never set to True in the current implementation.

**Data layer:**
- PostgreSQL — users, chats, messages, file metadata, memory
- Redis — sessions/cache (connection defined; usage limited in current code)
- ChromaDB — vector store for RAG embeddings
- MinIO/S3 — raw uploaded files and media

**Key backend subdirectories:**
- `app/orchestrator/` — request routing, model selection, context assembly, memory management
- `app/rag/` — chunker, embedder, vector_store, retriever
- `app/services/` — one service per domain: chat, voice, image, file, search, memory, web_parser, deep_research, model_selector, mws_gpt_client
- `app/processors/` — content normalization (defined but not integrated into main request flow)
- `app/core/` — security, exceptions, logging

## Tech stack

| Layer | Stack |
|---|---|
| Frontend | SvelteKit 2.5, Svelte 5, TypeScript, Tailwind CSS 4, Bits UI, TipTap |
| Backend | FastAPI 0.111, Python 3.11, asyncio, uvicorn |
| Database | PostgreSQL 15, Redis 7, ChromaDB 0.4, MinIO |
| Infrastructure | Docker, Docker Compose |
| External APIs | MWS GPT API (all AI), Yandex/Google Search, BeautifulSoup4 + httpx |

## Deployment

Local dev service URLs after `docker compose up -d`:
- Frontend (OpenWebUI): http://localhost:8080
- Backend API: http://localhost:8000
- Swagger docs: http://localhost:8000/docs
- MinIO console: http://localhost:9001 (minioadmin/minioadmin)
- Frontend dev server: http://localhost:5173 (when running `npm run dev`)

Required env vars before first run (copy `.env.example` → `.env`):
- `MWS_GPT_API_KEY` — MWS GPT API key
- `SECRET_KEY` — random 32-byte hex string for JWT signing

Production:
```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

## API

Base URL: `http://localhost:8000/api/v1` — interactive docs at `/docs`.

All endpoints except `/auth/register` and `/auth/login` require `Authorization: Bearer <token>`.

| Group | Endpoints |
|---|---|
| Auth | `POST /auth/register`, `POST /auth/login`, `GET /auth/me` |
| Chat | `GET /chat/`, `POST /chat/`, `POST /chat/stream` (SSE), `GET /chat/{id}/messages`, `PATCH /chat/{id}` (rename), `POST /chat/{id}/generate-title`, `DELETE /chat/{id}` |
| Files | `POST /files/upload`, `GET /files/`, `DELETE /files/{id}` |
| Memory | `GET /memory/`, `POST /memory/`, `DELETE /memory/{id}` |
| Models | `GET /models/` |
| Search | `GET /search/` |
| Health | `GET /health` |
| OpenAI compat | `POST /v1/chat/completions`, `GET /v1/models` |

## Design principles

- All AI requests go through MWS GPT API — no other AI providers.
- All external integrations (MWS GPT, search APIs, storage) are isolated in `services/` and must be replaceable without touching orchestration logic.
- Frontend is an OpenWebUI fork — prefer extending existing components over creating new ones.
- Context is a first-class concept: every response considers chat history, user memory, and any attached content.
- Async everywhere in the backend; keep the frontend minimal.
- The project must launch with a single `docker compose up -d`.

## README template

`docs/readme-template.md` defines the required README structure and style: English, laconic, emoji for section headers only, keep the heading structure from the template.

## UI style

All UI work follows the MTS True Tech Arena brand aesthetic. Full spec in `docs/ui-style.md`.
