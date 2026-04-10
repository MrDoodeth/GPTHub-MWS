# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

GPTHub — a unified AI workspace (hackathon project for True Tech Hack 2026). Built as a fork of OpenWebUI, it provides a single chat interface for text, voice, image, file, and web-search interactions, with automatic model routing and long-term user memory. All AI requests go through the MWS GPT API (`https://api.gpt.mws.ru/v1/`). The API key is stored in `.env` (see `docs/MAIN-INFO.md` for reference).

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
uvicorn app.main:app --reload          # dev server
pytest                                  # all tests
pytest tests/test_api/test_chat.py     # single test file
pytest -k "test_name"                  # single test by name
alembic upgrade head                   # run DB migrations
alembic revision --autogenerate -m "description"  # new migration
```

### Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev       # dev server
npm run build     # production build
npm run lint      # ESLint
```

## Architecture

The system has three layers:

**Frontend** (`frontend/src/`) — React 18 + TypeScript + Zustand. Thin UI layer: collects user input, calls backend API, renders responses. No business logic. State lives in `stores/`. API calls go through `services/api.ts` and domain-specific service files.

**Backend** (`backend/app/`) — FastAPI orchestration hub. Request flow:
1. API endpoint (`api/v1/`) receives request
2. `orchestrator/request_orchestrator.py` routes by request type (chat/voice/image/file/search/memory)
3. `orchestrator/model_router.py` selects the right MWS GPT model automatically (LLM for text, VLM for images, ASR for audio, image-gen for generation) — or uses the user's manual selection
4. The appropriate service (`services/`) handles domain logic
5. If RAG is needed, `rag/` pipeline runs: chunker → embedder → vector_store → retriever
6. Context is assembled: chat history + user memory + file content + RAG results + web search results
7. Response is returned; results may be persisted to DB or memory

**Data layer:**
- PostgreSQL — users, chats, messages, file metadata
- Redis — sessions, cache, Celery task queue
- ChromaDB — vector store for RAG embeddings
- MinIO/S3 — uploaded files and media

**Key backend subdirectories:**
- `app/orchestrator/` — request routing, model selection, context assembly, memory management
- `app/rag/` — chunker, embedder, vector_store, retriever
- `app/services/` — one service per domain (chat, voice, image, file, search, memory, web parser, MWS GPT client)
- `app/processors/` — content normalization before services (text, audio, image, file, link)
- `app/core/` — security, exceptions, logging

## Design principles

- All external integrations (MWS GPT, search APIs, storage) are isolated in `services/` and must be replaceable without touching orchestration logic
- Frontend components must not know backend internals — all communication goes through the API layer
- Context is a first-class concept: every response should consider chat history, user memory, and any attached content
- Async everywhere in the backend; keep the frontend minimal
- The project must launch with a single `docker compose up -d`

## README template

`docs/README-TEMPLATE.md` defines the required README structure and style: English, laconic, emoji for section headers only, keep the heading structure from the template.
