# 📌 GPTHub

One chat window for every AI task.

---

## 🧠 Overview

GPTHub is a unified AI workspace built on top of OpenWebUI. It routes text, voice, images, files, and web content through a single chat interface, detects what the user needs, and picks the right model automatically — or lets the user choose manually.

**Solves:** context loss from switching between multiple AI tools. Everything stays in one conversation thread with persistent long-term memory.

**Audience:** developers, AI engineers, and knowledge workers who use AI daily.

### 🚧 Challenges

- **SSE + async streaming through nginx:** `proxy_buffering off` + `chunked_transfer_encoding on` required to prevent response buffering.
- **RAG in a hackathon:** ChromaDB runs as a sidecar container; embeddings go through the same MWS GPT API, so no extra infrastructure is needed.
- **Model routing:** two-layer approach — fast regex heuristics for obvious cases (URL → web parse, image attachment → VLM), with an optional LLM-based router for ambiguous requests.

---

## 🚀 Features

- **Streaming chat** with MWS GPT API (OpenAI-compatible)
- **Automatic model routing** — text, VLM (image analysis), ASR (voice transcription), image generation
- **Manual model override** via dropdown
- **Voice input** — MediaRecorder → Whisper STT
- **File upload** — stored in MinIO; RAG retrieval via ChromaDB
- **Web parsing** — paste a URL, the assistant reads and summarizes the page
- **Web search** — Yandex or Google Search API integration
- **Deep research** — multi-hop query decomposition → search → synthesis
- **Long-term memory** — facts extracted from conversation and injected into future sessions
- **JWT authentication** — register/login, token in localStorage
- **OpenWebUI UI** — dark theme, sidebar, streaming message bubbles

---

## 🛠️ Tech Stack

- **Frontend:** SvelteKit 2.5, Svelte 5, TypeScript, Tailwind CSS 4, Bits UI, TipTap (fork of OpenWebUI 0.8.12)
- **Backend:** FastAPI 0.111, Python 3.11, SQLAlchemy async, Alembic, python-jose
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

| Service | URL |
|---|---|
| Frontend (OpenWebUI) | http://localhost:8080 |
| Backend API | http://localhost:8000 |
| Swagger docs | http://localhost:8000/docs |
| MinIO console | http://localhost:9001 |

### Development (without Docker)

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
npm run dev   # http://localhost:5173
```

---

## 🧩 Architecture

```
SvelteKit UI → POST /api/v1/chat/stream (SSE)
                 └─► RequestOrchestrator
                       ├─ detect request type (text/voice/image/file/search/web)
                       ├─ select model (auto or manual)
                       ├─ load user memory
                       ├─ run RAG if files attached
                       ├─ fetch/parse web if URL detected
                       └─► ChatService → MWS GPT API → stream back
```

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

- Complete RAG pipeline: auto-index files into ChromaDB on upload
- Tool calls / function calling via MWS GPT tool use API
- Celery + Redis task queue for async background indexing
- Multi-user workspace with shared channels
- Mobile-responsive layout
