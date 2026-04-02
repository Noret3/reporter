#!/bin/bash
set -e

echo "Applying migrations..."
uv run alembic upgrade head

echo "Starting API server..."

GRANIAN_ARGS=(
    --interface asginl
    --host 0.0.0.0
    --port 8000
    --access-log
    --loop uvloop
)

if [ -n "$API_WORKERS" ]; then
    GRANIAN_ARGS+=(--workers "$API_WORKERS")
fi


exec uv run granian "${GRANIAN_ARGS[@]}" main:APP