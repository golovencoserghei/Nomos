# Nomos — Architecture

## Overview

Nomos is a self-hosted, AI-powered knowledge base built around two core flows:

1. **Passive ingestion** — knowledge enters the system from multiple sources, gets processed into structured artifacts, and becomes searchable
2. **Active delivery** — the system proactively delivers relevant knowledge to developers (via MCP context injection and PR risk alerts)

---

## System Diagram

```
┌──────────────────────── Data Sources ────────────────────────────┐
│                                                                    │
│   GitHub            Jira / Linear     Meeting recordings          │
│   • push events     • ticket create   • Zoom / Meet               │
│   • PRs / reviews   • comments        • audio/video files         │
│   • comments        • status changes                              │
│                                        Manual upload              │
│                                        • docs, specs, post-mortems│
└───────────┬──────────────┬─────────────────┬──────────────────────┘
            │              │                 │
            ▼              ▼                 ▼
┌────────── Collectors (Celery workers) ───────────────────────────┐
│                                                                   │
│   GitHub Webhook     Jira Poller        Whisper (transcription)   │
│   Listener           (every 15 min)     audio → text             │
│                                                                   │
└───────────────────────────┬───────────────────────────────────────┘
                            │ raw_events
                            ▼
┌────────── Processing Pipeline ───────────────────────────────────┐
│                                                                   │
│  1. Chunking          split text into semantic blocks (≤300 ln)  │
│  2. LLM Analysis      extract: title, summary, type, tags        │
│  3. Embedding         nomic-embed-text → 768-dim vector          │
│  4. Draft creation    status=pending, TTL assigned, owner set     │
│                                                                   │
└───────────────────────────┬───────────────────────────────────────┘
                            │
          ┌─────────────────┼──────────────────────┐
          │                 │                      │
          ▼                 ▼                      ▼
    PostgreSQL           Qdrant              Dependency
    (artifacts,          (vectors,           Graph
     spaces, users,       filtered by        (modules,
     owners, drafts,      space_id)          deps,
     dep_graph)                              partners)
          │                 │
          └────────┬────────┘
                   │
     ┌─────────────┼──────────────────┐
     │             │                  │
     ▼             ▼                  ▼
FastAPI        Moderation         PR Analysis
REST API       Web UI             Agent
     │         (Next.js)               │
     │                                 │ GitHub PR comment
     ▼                                 ▼
MCP Client                    "⚠️ payments module affected,
(developer machine)            Partner ABC, last incident: ..."
```

---

## Components

### Backend (FastAPI)

The central service. Handles all API requests, orchestrates the AI pipeline, and manages data access.

```
backend/
├── app/
│   ├── api/routes/
│   │   ├── auth.py          # JWT authentication
│   │   ├── users.py         # user management
│   │   ├── projects.py      # project CRUD + members
│   │   ├── artifacts.py     # artifact CRUD + review workflow
│   │   ├── search.py        # semantic search endpoint
│   │   ├── owners.py        # owner registry (planned)
│   │   ├── drafts.py        # draft lifecycle (planned)
│   │   └── dependencies.py  # dep graph API (planned)
│   ├── models/              # SQLAlchemy ORM models
│   ├── schemas/             # Pydantic request/response schemas
│   ├── services/
│   │   ├── embedding.py     # text → vector (sentence-transformers)
│   │   ├── vector.py        # Qdrant operations
│   │   ├── auth.py          # JWT logic
│   │   └── access.py        # space-level access control
│   └── core/
│       ├── config.py        # env-based configuration
│       └── database.py      # async SQLAlchemy engine
```

### PostgreSQL — Relational Data

Stores all structured data: users, projects, spaces, artifacts, reviews, dependency graph.

**Key tables:**

| Table | Purpose |
|---|---|
| `users` | Authentication, identity |
| `projects` | Organizational containers (one per repo/product) |
| `spaces` | Cross-cutting contexts (partner, support, management) |
| `artifacts` | Core knowledge units |
| `artifact_spaces` | Many-to-many: artifact ↔ space |
| `artifact_reviews` | Approval history |
| `documents` | Source files (PDFs, meeting notes) |
| `owners` | Registered domain owners |
| `owner_domains` | owner ↔ module/tag/space mapping |
| `raw_events` | Raw incoming data from collectors |
| `drafts` | Pending artifacts with TTL |
| `modules` | Code modules from dep scanner |
| `module_deps` | Module → module dependency edges |
| `module_partners` | Module → affected partner mapping |

### Qdrant — Vector Search

Stores 768-dimensional embeddings for all approved artifacts. Filtered by `space_id` to enforce access isolation.

- Collection: `artifacts`
- Distance: COSINE
- Payload: `artifact_id`, `space_ids[]`, `tags[]`
- Search: filtered by `allowed_space_ids` from user's memberships

### Ollama — Local LLM

Self-hosted LLM for all AI tasks. Data never leaves the company server.

| Task | Model |
|---|---|
| Artifact generation from docs | Mistral 7B / Llama3 8B |
| PR risk analysis | Qwen 14B (better reasoning) |
| Tag suggestion | Mistral 7B |
| Meeting transcription | Whisper (separate) |
| Embeddings | nomic-embed-text |

LLM client is abstracted — swap to Claude API or OpenAI without changing agent code.

### Celery + Redis — Async Processing

Background workers for all async tasks:

| Worker | Trigger | Task |
|---|---|---|
| `github_collector` | Webhook event | Store raw event → generate draft |
| `jira_poller` | Every 15 min | Poll Jira API → store new events |
| `doc_processor` | Manual upload | Document → chunk → artifacts |
| `ttl_reaper` | Every hour | Expire overdue drafts |
| `repo_scanner` | Every 6 hours | Scan repos → update dep graph |
| `embedding_worker` | On artifact approve | Generate + upsert vector |

### MCP Client (TypeScript)

Installed on each developer's machine. Bridges Claude Code with the Nomos knowledge base.

- **Auto-detect:** finds `project_id` from `.nomos.json` in the repo
- **Context injection:** `UserPromptSubmit` hook → prepends relevant artifacts to every message
- **Session capture:** `/summarize-session` skill → sends artifacts for review
- Offline-safe: falls back silently if server unreachable

See [mcp-client.md](mcp-client.md) for full documentation.

---

## Data Flow: Document Upload

```
User uploads PDF/text
        │
        ▼
POST /api/v1/documents/upload
        │
        ▼
Document stored in PostgreSQL (status: processing)
        │
        ▼
Celery task: doc_processor
        │
        ├─ Read full document
        ├─ LLM: split into logical chunks
        ├─ For each chunk → generate:
        │    title, summary, content (300-600 tokens)
        │    artifact_type, suggested tags, suggested spaces
        │
        ▼
N drafts created (status: pending)
TTL assigned (30 days default)
Owner notified
        │
        ▼
Owner reviews in Web UI → approve / reject / edit
        │
        ▼ (on approve)
Embedding generated → upserted to Qdrant
Artifact visible in search
```

## Data Flow: GitHub PR

```
Developer opens PR
        │
        ▼
GitHub sends webhook → POST /webhooks/github
        │
        ▼
PR Analysis Agent triggered (Celery)
        │
        ├─ Extract diff → list of changed files
        ├─ Map files → modules (via dep graph)
        ├─ Find affected modules (transitive deps)
        ├─ Find affected partners
        ├─ Vector search: find artifacts tagged with these modules
        ├─ LLM: generate risk report
        │    "Files changed: payments/index.ts
        │     Module: payments
        │     Depends on: checkout, invoicing
        │     Affected partners: ABC, XYZ
        │     Related warnings: [3 artifacts]
        │     Risk level: HIGH"
        │
        ▼
POST comment to GitHub PR via GitHub App API
```

---

## Security

| Concern | Approach |
|---|---|
| Authentication | JWT HS256, 7-day tokens |
| Data isolation | All queries filtered by `space_id` / `project_id` |
| LLM privacy | Ollama runs locally, no external API calls |
| Secret storage | `.env` file, never committed to git |
| MCP client | Tokens stored with `0600` permissions |
| Transport | HTTPS in production |

---

## Infrastructure (Docker Compose)

```yaml
services:
  postgres:    PostgreSQL 16
  qdrant:      Qdrant latest
  redis:       Redis 7
  ollama:      Ollama (with model volumes)
  backend:     FastAPI app
  worker:      Celery worker
  beat:        Celery beat scheduler
  frontend:    Next.js app
```

All services communicate on an internal Docker network. Only `backend` (`:8000`) and `frontend` (`:3000`) are exposed.
