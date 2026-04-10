#!/usr/bin/env bash
set -euo pipefail

echo "→ Deploying with production compose override"
docker compose -f docker-compose.yml -f docker-compose.prod.yml pull
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
echo "✓ Deployed"
