FROM python:3.11-slim
COPY --from=ghcr.io/astral-sh/uv:0.11.7 /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project --no-cache
COPY server.py ./
USER 65534:65534
ENTRYPOINT ["/app/.venv/bin/python", "-B", "server.py"]
