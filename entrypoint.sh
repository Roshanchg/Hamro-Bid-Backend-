#!/bin/sh
set -e
python -c "import asyncio; from main import mainapp; from app.models.database import init_db; asyncio.run(init_db())"
exec uvicorn main:mainapp --host 0.0.0.0 --port 8000 --workers 2 --proxy-headers --forwarded-allow-ips '*'
