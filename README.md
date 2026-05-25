# Nomos

> **The AI brain for your engineering team.** Nomos turns scattered knowledge — PRs, commits, meetings, decisions — into a living, searchable memory that automatically surfaces what matters, right when it matters.

---

## The Problem

Knowledge in software companies dies in three places: **people's heads**, **Slack threads**, and **documents nobody reads**. When a senior engineer leaves, when an incident happens at 3am, when a new hire needs context — the knowledge is gone or impossible to find.

Every team has this problem. Nobody has solved it cleanly.

## The Solution

Nomos is a self-hosted AI knowledge base that:

- **Captures automatically** — pulls context from GitHub PRs, commits, Jira tickets, meeting recordings, and developer sessions
- **Understands structure** — tags knowledge by module, partner, owner, and category so it's findable by humans and AI alike
- **Warns proactively** — before a PR is merged, an AI agent analyzes the diff against your knowledge base and dependency map, then comments directly in GitHub: *"This touches the payments module. Partner ABC is affected. Last time this was changed, it broke invoicing."*
- **Lives on your server** — all data stays inside your infrastructure, processed by a local LLM instance

---

## Key Features

| Feature | Description |
|---|---|
| 🧠 **RAG-powered search** | Semantic search across all organizational knowledge |
| 📥 **Auto-ingestion** | GitHub, Jira, meeting recordings, manual upload |
| 🗺️ **Dependency mapping** | Continuous AI analysis of all repos → module dependency graph |
| ⚠️ **PR risk analysis** | Automatic risk alerts in GitHub PRs before merge |
| 👥 **Space-based access** | Knowledge scoped by project, partner, team, or support area |
| 🔁 **Draft lifecycle** | Auto-generated drafts with TTL — owners approve or they expire |
| 🔌 **MCP integration** | Claude Code gets your company context automatically |
| 🏠 **Fully self-hosted** | Your data never leaves your infrastructure |

---

## How It Works

```
Your team's data                  Nomos                      Your developers
─────────────────    ──────────────────────────────    ──────────────────────
GitHub PRs       ──►                                 
Jira tickets     ──►  AI Processing Pipeline    ──►  Claude Code gets
Meeting notes    ──►  → chunk → embed → tag          company context
Manual docs      ──►                                 automatically
                      Knowledge Base (RAG)       ──►  PR gets risk analysis
                      Dependency Graph               before merge
                      Owner Registry             ──►  Web UI for review
                                                     and moderation
```

---

## Quick Start

```bash
# Clone the repo
git clone git@github.com:golovencoserghei/Nomos.git
cd Nomos

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Start everything
docker compose up -d

# Open the UI
open http://localhost:3000
```

See [docs/development.md](docs/development.md) for full setup guide.

---

## Documentation

| Document | Description |
|---|---|
| [docs/concept.md](docs/concept.md) | Product vision and core concepts |
| [docs/architecture.md](docs/architecture.md) | Technical architecture deep-dive |
| [docs/development.md](docs/development.md) | Local setup and developer guide |
| [docs/api-reference.md](docs/api-reference.md) | Full REST API reference |
| [docs/artifact-schema.md](docs/artifact-schema.md) | Artifact data model and types |
| [docs/mcp-client.md](docs/mcp-client.md) | MCP client for Claude Code |
| [docs/roadmap.md](docs/roadmap.md) | Roadmap and current status |

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        Your Server                           │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │  FastAPI     │  │ PostgreSQL   │  │     Qdrant       │  │
│  │  Backend     │  │ (metadata,   │  │ (vector search)  │  │
│  │  + AI Agent  │  │  artifacts,  │  │                  │  │
│  └──────┬───────┘  │  dep graph)  │  └──────────────────┘  │
│         │          └──────────────┘                         │
│  ┌──────▼───────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │  Celery      │  │    Redis     │  │  Ollama (LLM)    │  │
│  │  Workers     │  │  (queues)    │  │  local, private  │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
│                                                              │
│  ┌───────────────────────────────────────────────────────┐  │
│  │                   Next.js Web UI                       │  │
│  │   Knowledge browser · Review queue · Dep map viewer   │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
         ▲                              ▲
         │ HTTPS                        │ MCP
┌────────┴──────────┐        ┌──────────┴───────┐
│  GitHub / Jira    │        │  Developer       │
│  (webhooks + API) │        │  Claude Code     │
└───────────────────┘        └──────────────────┘
```

---

## Tech Stack

- **Backend:** Python 3.12, FastAPI, SQLAlchemy (async), Alembic
- **Databases:** PostgreSQL 16, Qdrant (vector search)
- **AI / LLM:** Ollama (local), sentence-transformers
- **Queue:** Redis + Celery
- **Frontend:** Next.js 14, Tailwind CSS, React Query
- **MCP Client:** TypeScript / Node.js
- **Infrastructure:** Docker Compose

---

## Roadmap

- [x] Core knowledge base (artifacts, spaces, search)
- [x] Approval workflow with reviews
- [x] Semantic search via Qdrant
- [ ] MCP client for Claude Code
- [ ] Meeting recording transcription (Whisper)
- [ ] GitHub + Jira collectors
- [ ] Draft TTL lifecycle
- [ ] Automated dependency mapping
- [ ] PR risk analysis agent

See [docs/roadmap.md](docs/roadmap.md) for detailed phases.

---

## License

Private. All rights reserved.
