# Development Guide

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) + Docker Compose v2
- [Git](https://git-scm.com/)
- (Optional) Python 3.12 for local backend dev
- (Optional) Node.js 20 for local frontend dev

---

## Quick Start

```bash
# 1. Clone
git clone git@github.com:golovencoserghei/Nomos.git
cd Nomos

# 2. Configure environment
cp .env.example .env
# Open .env and fill in required values (see below)

# 3. Start all services
docker compose up -d

# 4. Check everything is running
docker compose ps

# 5. Open the UI
open http://localhost:3000

# 6. API docs (Swagger)
open http://localhost:8000/docs
```

---

## Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
# Database
DATABASE_URL=postgresql+asyncpg://nomos:nomos@postgres:5432/nomos_db
POSTGRES_USER=nomos
POSTGRES_PASSWORD=nomos
POSTGRES_DB=nomos_db

# Security
SECRET_KEY=your-super-secret-key-change-this-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=10080   # 7 days

# Qdrant
QDRANT_HOST=qdrant
QDRANT_PORT=6333

# Ollama
OLLAMA_HOST=ollama
OLLAMA_PORT=11434
OLLAMA_MODEL=mistral          # or llama3, qwen2.5
EMBEDDING_MODEL=nomic-embed-text

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000

# CORS
ALLOWED_ORIGINS=http://localhost:3000

# GitHub App (for PR analysis and webhooks)
GITHUB_APP_ID=
GITHUB_PRIVATE_KEY_PATH=/secrets/github-app.pem
GITHUB_WEBHOOK_SECRET=

# Jira (optional)
JIRA_BASE_URL=https://yourcompany.atlassian.net
JIRA_EMAIL=
JIRA_API_TOKEN=
```

---

## Project Structure

```
Nomos/
├── backend/                    # Python / FastAPI
│   ├── app/
│   │   ├── api/
│   │   │   ├── deps.py         # FastAPI dependencies (auth, db)
│   │   │   └── routes/         # API route handlers
│   │   ├── core/
│   │   │   ├── config.py       # Settings from environment
│   │   │   └── database.py     # Async SQLAlchemy engine
│   │   ├── models/             # SQLAlchemy ORM models
│   │   ├── schemas/            # Pydantic request/response schemas
│   │   ├── services/           # Business logic (search, embedding, etc.)
│   │   └── main.py             # FastAPI app entry point
│   ├── Dockerfile
│   └── pyproject.toml
│
├── frontend/                   # Next.js / TypeScript
│   ├── app/
│   │   ├── (app)/              # Authenticated routes
│   │   │   ├── dashboard/
│   │   │   ├── artifacts/
│   │   │   ├── projects/
│   │   │   └── settings/
│   │   └── layout.tsx
│   ├── components/
│   ├── lib/
│   │   ├── api.ts              # API client (axios)
│   │   ├── auth.ts             # Auth helpers
│   │   └── types.ts            # TypeScript interfaces
│   └── package.json
│
├── docs/                       # Documentation
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Local Development (without Docker)

### Backend

```bash
cd backend

# Create virtual environment
python3.12 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -e ".[dev]"

# Run migrations
alembic upgrade head

# Start server (with hot reload)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`.  
Swagger UI: `http://localhost:8000/docs`

### Frontend

```bash
cd frontend

npm install
npm run dev
```

The UI will be available at `http://localhost:3000`.

### Infrastructure only (Postgres + Qdrant + Redis + Ollama)

```bash
# Start only infrastructure services
docker compose up -d postgres qdrant redis ollama

# Pull the embedding model
docker compose exec ollama ollama pull nomic-embed-text

# Pull the LLM model
docker compose exec ollama ollama pull mistral
```

---

## Database Migrations

Nomos uses [Alembic](https://alembic.sqlalchemy.org/) for database migrations.

```bash
cd backend

# Create a new migration
alembic revision --autogenerate -m "describe your change"

# Apply all pending migrations
alembic upgrade head

# Rollback one step
alembic downgrade -1

# Show current state
alembic current
```

---

## Ollama Models

First run requires pulling models:

```bash
# Embedding model (required)
docker compose exec ollama ollama pull nomic-embed-text

# LLM for artifact generation and analysis (choose one)
docker compose exec ollama ollama pull mistral        # fast, 7B
docker compose exec ollama ollama pull llama3         # balanced, 8B
docker compose exec ollama ollama pull qwen2.5:14b    # best quality, 14B

# Check available models
docker compose exec ollama ollama list
```

---

## Useful Commands

```bash
# View logs
docker compose logs -f backend
docker compose logs -f worker

# Restart a service
docker compose restart backend

# Shell into backend container
docker compose exec backend bash

# Run a Celery task manually
docker compose exec worker celery -A app.worker call app.tasks.process_document --args='["doc-uuid"]'

# Reset everything (⚠️ deletes all data)
docker compose down -v
docker compose up -d
```

---

## Creating Your First Project

1. Open `http://localhost:3000`
2. Register an account
3. Create a project: **Projects → New Project**
4. Upload a document (meeting notes, spec, post-mortem): **Artifacts → Upload Document**
5. Review the AI-generated artifacts in the review queue
6. Approve relevant ones — they become searchable

---

## Common Issues

**Backend fails to start: `relation "users" does not exist`**
```bash
docker compose exec backend alembic upgrade head
```

**Qdrant connection refused**
```bash
# Check Qdrant is running
docker compose ps qdrant
# Check logs
docker compose logs qdrant
```

**Ollama model not found**
```bash
docker compose exec ollama ollama pull mistral
```

**Frontend can't connect to API**
Check `NEXT_PUBLIC_API_URL` in your `.env` matches where the backend is running.
