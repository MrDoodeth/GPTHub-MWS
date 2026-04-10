# API Reference

Base URL: `http://localhost:8000/api/v1`

Interactive docs: `http://localhost:8000/docs`

## Auth

| Method | Path | Description |
|---|---|---|
| POST | `/auth/register` | Register → returns `access_token` |
| POST | `/auth/login` | Login → returns `access_token` |
| GET | `/auth/me` | Current user info |

All other endpoints require `Authorization: Bearer <token>`.

## Chat

| Method | Path | Description |
|---|---|---|
| GET | `/chat/` | List user's chats |
| POST | `/chat/` | Non-streaming message |
| POST | `/chat/stream` | **SSE streaming** message |
| GET | `/chat/{id}/messages` | Message history |
| DELETE | `/chat/{id}` | Delete chat |

### Stream request body
```json
{
  "chat_id": "optional-uuid",
  "message": "Hello",
  "model": null,
  "file_ids": [],
  "image_urls": []
}
```

### Stream response (SSE)
Each `data:` line is JSON:
```json
{"chat_id": "...", "model": "mistral-nemo-instruct-2407"}
{"content": "Hello"}
{"content": "!"}
data: [DONE]
```

## Files

| Method | Path | Description |
|---|---|---|
| POST | `/files/upload` | Upload file (multipart) |
| GET | `/files/` | List user's files |
| DELETE | `/files/{id}` | Delete file |

## Memory

| Method | Path | Description |
|---|---|---|
| GET | `/memory/` | List memories |
| POST | `/memory/` | Create memory item |
| DELETE | `/memory/{id}` | Delete memory |

## Models

| Method | Path | Description |
|---|---|---|
| GET | `/models/` | List available MWS GPT models |

## Search

| Method | Path | Description |
|---|---|---|
| POST | `/search/` | Web search (`{"query": "...", "max_results": 5}`) |

## Health

```
GET /health → {"status": "ok", "version": "0.1.0"}
```
