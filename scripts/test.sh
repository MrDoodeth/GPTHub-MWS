#!/usr/bin/env bash
set -euo pipefail

cd backend
pip install -q aiosqlite pytest-asyncio httpx
pytest tests/ -v
