# Adapted from backend/Dockerfile
# Also see https://docs.astral.sh/uv/guides/integration/docker/

# ---
# Stage 1: build the application in the `/app` directory.
# ---

ARG REGISTRY_PREFIX_DOCKER_HUB
FROM ${REGISTRY_PREFIX_DOCKER_HUB}astral/uv:python3.14-bookworm-slim AS builder
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

# Omit development dependencies
ENV UV_NO_DEV=1

# Disable Python downloads, because we want to use the system interpreter
# across both images.
ENV UV_PYTHON_DOWNLOADS=0

WORKDIR /app

# Copy nanobot project first (from build context)
COPY . /app/nanobot

# Copy dependencies from workspace using additional_contexts
COPY --from=workspace mcp/mcp-nutrition /app/mcp/mcp-nutrition
COPY --from=workspace nanobot-websocket-channel/nanobot-webchat /app/nanobot-websocket-channel/nanobot-webchat
COPY --from=workspace nanobot-websocket-channel/nanobot-channel-protocol /app/nanobot-websocket-channel/nanobot-channel-protocol

# Fix workspace references to use paths (no workspace root inside Docker)
RUN sed -i 's|mcp-nutrition = { workspace = true, editable = true }|mcp-nutrition = { path = "../mcp/mcp-nutrition", editable = true }|g' /app/nanobot/pyproject.toml
RUN sed -i 's|nanobot-webchat = { workspace = true, editable = true }|nanobot-webchat = { path = "../nanobot-websocket-channel/nanobot-webchat", editable = true }|g' /app/nanobot/pyproject.toml
RUN sed -i 's|nanobot-channel-protocol = { workspace = true }|nanobot-channel-protocol = { path = "../nanobot-channel-protocol" }|g' /app/nanobot-websocket-channel/nanobot-webchat/pyproject.toml

# Sync the nanobot project
RUN --mount=type=cache,target=/root/.cache/uv \
    cd /app/nanobot && uv sync --no-dev

# ---
# Stage 2: use a final image without uv
# ---

ARG REGISTRY_PREFIX_DOCKER_HUB
FROM ${REGISTRY_PREFIX_DOCKER_HUB}python:3.14.2-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV LANG=C.UTF-8

RUN apt-get update && apt-get install -y --no-install-recommends gosu && rm -rf /var/lib/apt/lists/*

ARG APP_UID=1000
ARG APP_GID=1000

RUN groupadd --system --gid "${APP_GID}" appgroup && \
    useradd --system --gid "${APP_GID}" --uid "${APP_UID}" --create-home appuser

COPY --from=builder --chown=appuser:appgroup /app /app

ENV PATH="/app/nanobot/.venv/bin:$PATH"

WORKDIR /app

USER appuser

CMD ["python", "/app/nanobot/entrypoint.py"]
