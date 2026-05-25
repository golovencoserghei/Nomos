# Roadmap

## Vision

Nomos becomes the default knowledge layer for engineering teams — the system that ensures no architectural decision is made in ignorance of what came before, and no incident repeats itself.

---

## Phase 0 — Core Knowledge Base ✅

**Status: Complete**

The foundation: a working RAG system that can store, search, and retrieve knowledge artifacts.

- [x] FastAPI backend with async PostgreSQL
- [x] Artifact CRUD with approval workflow (pending → approved → archived)
- [x] Semantic search via Qdrant + sentence-transformers
- [x] Project and Space organization
- [x] User authentication (JWT)
- [x] Artifact types: architecture, warning, precedent, onboarding, agreement
- [x] Usefulness metrics (retrieval count, upvotes)
- [x] Next.js Web UI: artifact browser, review queue, project management
- [x] Docker Compose infrastructure

---

## Phase 1 — Document Processing Pipeline 🔄

**Status: In progress**

Turn raw documents into structured knowledge with minimal human effort.

- [ ] Document upload endpoint (PDF, Markdown, plain text)
- [ ] AI pipeline: document → semantic chunks → artifact drafts
- [ ] LLM-powered field extraction: title, summary, type, tags, spaces
- [ ] Bulk review UI: see all drafts from one document, approve/reject/edit
- [ ] Meeting recording transcription (Whisper, self-hosted)
- [ ] Source tracking: which document did this artifact come from

**Target:** Upload a 5-page meeting summary → review 8–12 auto-generated artifacts in 5 minutes.

---

## Phase 2 — MCP Client 📋

**Status: Planned**

Connect Nomos to developers' Claude Code sessions.

- [ ] TypeScript MCP server (`@nomos/mcp-client`)
- [ ] `nomos setup` — interactive first-time configuration
- [ ] `nomos init` — bind a repo to a Nomos project
- [ ] MCP tool: `search_knowledge`
- [ ] MCP tool: `submit_artifact`
- [ ] MCP tool: `get_project_info`
- [ ] `UserPromptSubmit` hook — auto-inject context on every message
- [ ] `/summarize-session` skill
- [ ] Local dashboard at `localhost:3333`
- [ ] Offline fallback (never blocks developer work)

**Target:** Developer opens a repo, asks Claude a question, gets company-specific context automatically.

---

## Phase 3 — Collectors & Draft Lifecycle 📋

**Status: Planned**

Zero-effort knowledge capture: the system listens and generates drafts on its own.

- [ ] GitHub webhook listener (push, PR open/merge, PR review, issue comments)
- [ ] Jira / Linear API poller (new tickets, status changes, comments)
- [ ] Raw event storage and deduplication
- [ ] Draft auto-generation from events (via LLM)
- [ ] Three-tier TTL system:
  - `critical` (7 days) — incidents, hotfixes
  - `architecture` (30 days) — design decisions
  - `observation` (14 days) — patterns, small notes
- [ ] Celery TTL reaper worker
- [ ] Owner registry: register domain experts per module/tag/space
- [ ] Git-blame based owner auto-assignment
- [ ] Owner notification system (email / Slack)

**Target:** A merged PR that fixes an incident auto-generates a `warning` artifact draft. Owner gets notified, reviews in 2 clicks.

---

## Phase 4 — Dependency Mapper 📋

**Status: Planned**

Build a live map of how your codebase is connected.

- [ ] Repository scanner (Celery beat, runs every 6 hours)
- [ ] Python AST import analysis
- [ ] TypeScript/JavaScript import analysis (ts-morph)
- [ ] `package.json` / `pyproject.toml` dependency extraction
- [ ] Module → module dependency graph (PostgreSQL)
- [ ] Module → partner mapping (which modules affect which business partners)
- [ ] Dependency map viewer in Web UI
- [ ] API: `GET /dependencies/{module}` → affected modules + partners
- [ ] Confidence score decay: when a module changes, related artifacts degrade

**Target:** Developer can ask "what breaks if I change the payments module?" and get a precise answer.

---

## Phase 5 — PR Risk Analysis Agent 📋

**Status: Planned**

The flagship feature: automatic risk analysis directly in every PR.

- [ ] GitHub App webhook: `pull_request.opened` + `pull_request.synchronize`
- [ ] Diff parser: changed files → affected modules
- [ ] Transitive dependency resolution (via dep graph)
- [ ] Affected partner identification
- [ ] Vector search: find warning + architecture artifacts for affected modules
- [ ] LLM risk report generation
- [ ] GitHub PR comment posting (via GitHub App)
- [ ] Risk level classification: LOW / MEDIUM / HIGH / CRITICAL
- [ ] PR analysis history (logged in `pr_analyses` table)
- [ ] Analysis time target: < 30 seconds

**Example PR comment:**
```
🔍 Nomos Risk Analysis

Files changed: payments/index.ts, payments/cache.ts
Module: payments → depends on: checkout, invoicing
Affected partners: ABC Corp, XYZ Ltd

⚠️ HIGH — 2 warnings found:
  • "Always flush cache after price update" (score: 0.94)
  • "Payments module: race condition on concurrent writes" (score: 0.71)

📐 1 architecture note:
  • "Why payments uses saga pattern" (score: 0.88)
```

---

## Phase 6 — Enterprise Features 📋

**Status: Future**

- [ ] SSO / SAML authentication
- [ ] Role-based access control (RBAC) per space
- [ ] Multi-tenant support
- [ ] Audit log
- [ ] Slack bot (search from Slack, review drafts from Slack)
- [ ] VS Code extension (alternative to MCP client)
- [ ] REST API webhooks (notify external systems on artifact approval)
- [ ] Analytics dashboard: knowledge health score, coverage by module
- [ ] Artifact export (JSON, Markdown, PDF)

---

## Success Metrics

| Metric | Phase 0 | Phase 5 target |
|---|---|---|
| Artifacts in base | 0 | 1,000+ |
| Search queries/day | — | 50+ |
| PRs analyzed | — | 100% of PRs |
| Incidents predicted | — | Track & measure |
| Onboarding time (new hire) | baseline | –40% |
| "I didn't know" incidents | baseline | –60% |
