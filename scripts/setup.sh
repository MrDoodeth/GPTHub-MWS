#!/usr/bin/env bash
set -euo pipefail

echo "→ Copying .env.example to .env (edit it to set your API keys)"
cp -n .env.example .env || true

echo "→ Building Docker images"
docker compose build

echo "→ Starting services"
docker compose up -d

echo "→ Waiting for backend to be healthy…"
for i in $(seq 1 30); do
  if curl -sf http://localhost:8000/api/v1/health > /dev/null; then
    echo "✓ Backend is up"
    break
  fi
  sleep 2
done

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  GPTHub is running"
echo "  Frontend : http://localhost:3000"
echo "  Backend  : http://localhost:8000/docs"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
