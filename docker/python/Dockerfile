FROM python:3.13-slim AS builder

ARG WORK_DIR="/app"

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONIOENCODING=utf-8 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PYTHONPATH="${WORK_DIR}" \
    PATH="/usr/local/bin:/opt/venv/bin:$PATH"

RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc curl ca-certificates libproj-dev libssl-dev \
    && rm -rf /var/lib/apt/lists/* \
    && curl -LsSf https://astral.sh/uv/install.sh | sh \
    && cp /root/.local/bin/uv /usr/local/bin/uv

WORKDIR ${WORK_DIR}

COPY backend/ ./
COPY uv.lock ./
COPY pyproject.toml ./
RUN uv sync --locked --no-dev --no-cache

FROM python:3.13-slim

ARG WORK_DIR="/app"

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONIOENCODING=utf-8 \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PYTHONPATH="${WORK_DIR}" \
    PATH="/usr/local/bin:/opt/venv/bin:$PATH"

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        netcat-openbsd \
        curl \
        ca-certificates \
        iputils-ping \
        dnsutils \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /usr/local/bin/uv /usr/local/bin/uv
COPY --from=builder /opt/venv /opt/venv
COPY --from=builder ${WORK_DIR} ${WORK_DIR}

WORKDIR ${WORK_DIR}

COPY docker/python/api_entrypoint.sh /usr/local/bin/api_entrypoint.sh
COPY docker/python/worker_entrypoint.sh /usr/local/bin/worker_entrypoint.sh

RUN chmod +x /usr/local/bin/api_entrypoint.sh \
              /usr/local/bin/worker_entrypoint.sh && \
    mkdir -p media
