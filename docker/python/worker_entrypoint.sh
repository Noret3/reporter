#!/bin/bash
set -e


echo "Starting Taskiq worker..."
exec uv run taskiq worker \
  services.worker:taskiq_broker \
  --workers "${QUEUE_WORKERS:-4}"
