# syntax=docker/dockerfile:1
FROM ghcr.io/astral-sh/uv:0.13.7 AS uv

FROM python:3.13.18-slim AS base
ENV PATH=/opt/venv/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_PYTHON_DOWNLOADS=never
WORKDIR /workspace/mcp
RUN useradd --create-home --uid 10001 app

FROM base AS runtime-deps
COPY --from=uv /uv /bin/uv
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --no-dev --no-install-project

# Tests, linters and type checks. The repository is mounted on /workspace.
FROM runtime-deps AS dev
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --no-install-project
ENV PYTHONPATH=/workspace/mcp/src
USER app

FROM base AS production
COPY --from=runtime-deps /opt/venv /opt/venv
COPY src ./src
ENV PYTHONPATH=/workspace/mcp/src
USER app
CMD ["python", "-m", "culinary_mcp.server"]
