# 📌 GPTHub

One chat window for every AI task.

---

## 🧠 Overview

GPTHub is a unified AI workspace that routes text, voice, images, files, and web content through a single chat interface. The system detects what the user needs and picks the right model automatically — or lets the user choose manually.

**Solves:** context loss from switching between multiple AI tools. Everything stays in one conversation thread with persistent long-term memory.

**Audience:** developers, AI engineers, and knowledge workers who use AI daily.

### 🚧 Challenges

- **SSE + async streaming**: FastAPI + asyncio streaming through nginx without buffering — solved with `proxy_buffering off` and `chunked_transfer_encoding on`.
- **RAG in a hackathon**: ChromaDB runs as a sidecar container; embeddings use the same MWS GPT API so no extra service is needed.
- **Model routing**: a two-layer approach — fast regex heuristics for obvious cases (URL in message → web parse, "нарисуй" → image gen), with the model name passed through to the OpenAI-compatible client.

---

## 🚀 Features

- **Streaming chat** with OpenAI-compatible models via MWS GPT API
- **Automatic model routing** — text, VLM (image analysis), ASR (voice), image generation
- **Manual model override** via dropdown
- **Voice input** — hold-to-record using MediaRecorder, transcribed by Whisper
- **File upload & RAG** — files indexed into ChromaDB, retrieved per query
- **Web parsing** — paste a URL, the assistant reads the page
- **Web search** — Yandex or Google Search API integration
- **Long-term memory** — facts extracted from conversation and injected into future sessions
- **JWT authentication** — register/login, token stored in localStorage
- **OpenWebUI-inspired UI** — dark theme, sidebar, streaming message bubbles

---

## 🛠️ Tech Stack

- **Frontend:** React 18, TypeScript 5, Vite, Tailwind CSS, Zustand, Axios, react-markdown
- **Backend:** FastAPI 0.111, Python 3.11, SQLAlchemy async, Alembic, python-jose
- **Database:** PostgreSQL 15, Redis 7, ChromaDB 0.5, MinIO
- **AI / APIs:** MWS GPT API (OpenAI-compatible), Whisper ASR, Stable Diffusion
- **Infrastructure:** Docker Compose, Nginx

---

## ⚙️ Installation & Run

### Prerequisites

- Docker 24+ and Docker Compose v2

### Environment

```bash
cp .env.example .env
```

Edit `.env` and set at minimum:

```env
MWS_GPT_API_KEY=sk-your-key-here
SECRET_KEY=your-random-32-char-string
```

### Run

```bash
docker compose up -d
```

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| Swagger docs | http://localhost:8000/docs |
| MinIO console | http://localhost:9001 |

Or use the setup script:

```bash
bash scripts/setup.sh
```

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
npm run dev
```

---

## 🧩 Architecture

```
React UI → POST /api/v1/chat/stream (SSE)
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
POST /api/v1/auth/login      — get JWT token
POST /api/v1/chat/stream     — SSE streaming chat
POST /api/v1/files/upload    — upload file for RAG
GET  /api/v1/memory/         — list long-term memories
GET  /api/v1/health          — health check
```

---

## 🔮 Future Improvements

- Deep research mode: multi-step planning + search + synthesis in one response
- Presentation generation from uploaded documents
- Tool calls / function calling via MWS GPT tool use API
- Multi-user workspace with shared chat rooms
- Celery + Redis task queue for async background indexing
- Mobile-responsive layout
