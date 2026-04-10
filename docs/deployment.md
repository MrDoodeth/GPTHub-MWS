# Deployment

## Local (development)

```bash
cp .env.example .env
# Set MWS_GPT_API_KEY in .env
docker compose up -d
```

Services:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Swagger docs: http://localhost:8000/docs
- MinIO console: http://localhost:9001 (minioadmin/minioadmin)

## Production

```bash
cp .env.example .env
# Set a strong SECRET_KEY and MWS_GPT_API_KEY
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

## DB migrations

```bash
# Inside backend container or venv:
alembic upgrade head

# Generate a new migration after model changes:
alembic revision --autogenerate -m "describe change"
```

## Environment variables

See `.env.example` for the full list. Required before first run:
- `MWS_GPT_API_KEY` — your MWS GPT API key
- `SECRET_KEY` — random 32-byte hex string for JWT signing

## Scaling

- Backend: increase `--workers` in production CMD (or add replicas in k8s)
- ChromaDB: switch to persistent mode or hosted instance
- MinIO: replace with AWS S3 by changing `MINIO_ENDPOINT` and credentials
