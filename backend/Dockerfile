FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential curl \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml .
# install deps only (no source yet) for layer cache
RUN pip install --no-cache-dir hatchling && \
    pip install --no-cache-dir \
        fastapi uvicorn[standard] sqlalchemy[asyncio] asyncpg alembic \
        "pydantic[email]" pydantic-settings "python-jose[cryptography]" "passlib[bcrypt]" \
        python-multipart qdrant-client sentence-transformers httpx python-slugify email-validator

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
