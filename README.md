# 📌 GPTHub

One chat window for every AI task.

---

## 🧠 Overview

GPTHub is a unified AI workspace built on top of OpenWebUI. It routes text, voice, images, files, and web content through a single chat interface, detects what the user needs, and picks the right model automatically — or lets the user choose manually.

**Solves:** context loss from switching between multiple AI tools. Everything stays in one conversation thread with persistent long-term memory.

**Audience:** developers, AI engineers, and knowledge workers who use AI daily.

---

## 🚀 Features

- **Streaming chat** with MWS GPT API
- **Automatic model routing** — text, VLM (image analysis), ASR (voice transcription), image generation
- **Manual model override** via dropdown
- **Voice input** — MediaRecorder → Whisper STT
- **File upload** — stored in MinIO; RAG retrieval via ChromaDB
- **Web parsing** — paste a URL, the assistant reads and summarizes the page
- **Web search** — Yandex or Google Search API integration
- **Long-term memory** — facts extracted from conversation and injected into future sessions
- **JWT authentication** — register/login, token in localStorage
- **OpenWebUI UI** — dark theme, sidebar, streaming message bubbles

---

## 🛠️ Tech Stack

- **Frontend:** SvelteKit 2.5, Svelte 5, TypeScript, Tailwind CSS 4, Bits UI, TipTap (fork of OpenWebUI 0.8.12)
- **Backend:** FastAPI 0.111, Python 3.11, SQLAlchemy async, python-jose
- **Database:** PostgreSQL 15, Redis 7, ChromaDB 0.4, MinIO
- **AI / APIs:** MWS GPT API — text (Qwen3-235B), VLM (CoType Pro), ASR (Whisper), image gen (SD3.5), embeddings (bge-m3)
- **Infrastructure:** Docker Compose (6 services)

---

## ⚙️ Installation & Run

### Prerequisites

Docker 24+ and Docker Compose v2.

### Environment

```bash
cp .env.example .env
```

Set at minimum:

```env
MWS_GPT_API_KEY=sk-your-key-here
SECRET_KEY=your-random-32-char-hex-string
```

### Run

```bash
docker compose up -d
```

> **Note:** Wait 30–60 seconds after startup before opening the web UI — the backend and OpenWebUI need time to fully initialize.

| Service | URL |
|---|---|
| Frontend (OpenWebUI) | http://localhost:8080 |
| Backend API | http://localhost:8000 |
| Swagger docs | http://localhost:8000/docs |

---

## 🧩 Architecture

```
SvelteKit UI → POST /api/v1/chat/stream (SSE)
                 └─► RequestOrchestrator
                       ├─ detect request type (text, image etc...)
                       ├─ select model (auto or manual)
                       ├─ load user memory
                       ├─ run RAG if files attached
                       ├─ fetch/parse web if URL detected
                       └─► ChatService → MWS GPT API → stream back
```

**Model routing** works in two layers. First, a fast regex-based `RouterService` checks obvious signals: an image attachment triggers the VLM, an audio file goes to Whisper STT, a message matching a generation pattern routes to the image-gen model, a detected URL triggers the web parser, and a search-like phrase triggers the search pipeline. If the type is still ambiguous, an optional LLM-based `ModelSelectorService` makes the final call. All models are served through a single MWS GPT API endpoint — only the model name in the request changes.

See [docs/architecture.md](docs/architecture.md) for the full breakdown.

---

## 📡 API

Full reference: [docs/api.md](docs/api.md) or http://localhost:8000/docs

**Key endpoints:**

```
POST /api/v1/auth/login          — get JWT token
POST /api/v1/chat/stream         — SSE streaming chat
POST /api/v1/files/upload        — upload file for RAG
GET  /api/v1/memory/             — list long-term memories
GET  /api/v1/health              — health check
POST /v1/chat/completions        — OpenAI-compatible endpoint (for OpenWebUI)
```

---

## 🔮 Future Improvements

- Tool calls / function calling via MWS GPT tool use API
- Celery + Redis task queue for async background file indexing
- Multi-user workspace with shared channels
- Mobile-responsive layout
- Deep research: multi-hop query decomposition → search → synthesis
- Presentation generation from conversation context
