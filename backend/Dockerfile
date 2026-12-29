# syntax=docker/dockerfile:1
FROM ghcr.io/astral-sh/uv:0.13.7 AS uv

FROM python:3.13.18-slim AS base
ENV PATH=/opt/venv/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_PYTHON_DOWNLOADS=never
WORKDIR /workspace/backend
RUN useradd --create-home --uid 10001 app

# Dependencies come from the lockfile only, in a layer that source changes never invalidate.
FROM base AS runtime-deps
# Compiled once, here: nothing can write it later, and each start would compile it all again.
ENV UV_COMPILE_BYTECODE=1
COPY --from=uv /uv /bin/uv
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --no-dev

# Tests, linters and type checks. The repository is mounted on /workspace.
FROM runtime-deps AS dev
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked
USER app

FROM base AS production
COPY --from=runtime-deps /opt/venv /opt/venv
COPY alembic.ini ./
COPY alembic ./alembic
COPY app ./app
RUN python -m compileall -q app
USER app
EXPOSE 8000
CMD ["uvicorn", "app.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
