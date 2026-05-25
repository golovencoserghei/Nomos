# MCP Client

The Nomos MCP client is a local bridge between [Claude Code](https://claude.ai/code) and the Nomos knowledge base. It runs on each developer's machine and automatically enriches every Claude message with relevant company knowledge.

---

## What It Does

```
Developer types a message in Claude Code
           │
           ▼
    UserPromptSubmit hook intercepts
           │
           ▼
    MCP client searches Nomos for relevant artifacts
    (using the message text as the query)
           │
    ┌──────┴───────┐
    │              │
    ▼              ▼
No results      Results found
    │              │
    │              ▼
    │       Prepend [Knowledge base context] block
    │
    └──────► Message sent to Claude
```

Claude sees both the knowledge context and the developer's message — and responds with awareness of your company's specific architecture, decisions, and warnings.

---

## Installation

```bash
npm install -g @nomos/mcp-client
```

### First-time setup

```bash
nomos setup
```

This asks three questions:
1. **Server URL** — e.g. `http://10.0.0.5:8000`
2. **Email + password** — authenticates and stores a JWT token
3. **Auto-configure** — registers the MCP server and hooks in `~/.claude/settings.json`

After `setup`, the client works transparently. No further configuration needed.

---

## Project Binding

To connect a repository to a Nomos project, run once in the repo root:

```bash
nomos init
```

Interactive prompt:
```
? Select project (or create new):
  ❯ my-app          (123 artifacts)
    billing-service (87 artifacts)
    + Create new project
```

This creates `.nomos.json` in the project root:

```json
{
  "project_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Commit this file to git.** All team members automatically connect to the right project after `nomos setup` — no `init` needed again.

---

## How Project Detection Works

On every request, the MCP client:

1. Takes the current working directory from Claude Code
2. Walks up the directory tree looking for `.nomos.json`
3. Uses the `project_id` found in that file for all requests

```
Claude Code opened in: /home/dev/projects/my-app/src/payments
→ checks .nomos.json at:
  /home/dev/projects/my-app/src/payments   ✗
  /home/dev/projects/my-app/src            ✗
  /home/dev/projects/my-app                ✓ → project_id = "550e..."
```

Works correctly when working in multiple repos simultaneously — each has its own `.nomos.json`.

---

## MCP Tools

The client registers three tools that Claude can call:

### `search_knowledge`

Semantic search across the project's knowledge base.

```json
{
  "query": "what is the debounce delay in the search component and why",
  "limit": 5
}
```

Called automatically via hook on every message. Can also be called explicitly by Claude when it needs specific context.

### `submit_artifact`

Send an artifact for review.

```json
{
  "title": "Why we use WebSockets instead of polling",
  "summary": "Polling caused 10x more server load; switched to WS in Q2 2025.",
  "content": "Full explanation...",
  "artifact_type": "architecture",
  "tags": ["websockets", "realtime", "performance"]
}
```

Returns a review link:
```
Artifact submitted: http://10.0.0.5:3000/artifacts?id=<uuid>
Status: pending | Project: my-app
```

### `get_project_info`

Returns project name, description, and artifact count. Used by Claude to understand context at session start.

---

## `/summarize-session` Skill

Call at any point during a session to capture what was discussed:

```
/summarize-session
```

What happens:
1. The session history is collected
2. Claude analyzes it and generates structured artifact drafts
3. You review each draft (title, type, content)
4. Confirmed drafts are sent to Nomos for review via `submit_artifact`

Good time to call it: after solving a tricky problem, after a long debugging session, after making an architectural decision.

---

## How Context Injection Looks

The developer's message is invisible — they never see the injected context. Claude sees:

```
[Knowledge base context — my-app]
---
Title: Debounce in SearchInput
Type: architecture | Relevance: 0.91

We use a 300ms debounce on the search input to prevent
firing API requests on every keystroke. The delay was
chosen after user testing showed no noticeable lag...
---
Title: Known issue: search results cached per session
Type: warning | Relevance: 0.76

Search results are cached in the user's session for 60s.
This means a newly created item won't appear immediately...
---

[Developer message]
How should I add highlighting to the search results?
```

If no relevant artifacts are found (score below threshold), the message passes through unchanged.

---

## Settings (auto-configured by `nomos setup`)

The setup command writes to `~/.claude/settings.json`:

```json
{
  "mcpServers": {
    "nomos": {
      "command": "nomos",
      "args": ["serve"]
    }
  },
  "hooks": {
    "UserPromptSubmit": [
      {
        "matcher": "",
        "hooks": [
          {
            "type": "command",
            "command": "nomos inject-context"
          }
        ]
      }
    ]
  }
}
```

### Configuration file

`~/.config/nomos/config.json` — global per-user config (not per-repo):

```json
{
  "api_url": "http://10.0.0.5:8000",
  "access_token": "eyJ...",
  "search_limit": 5,
  "search_score_threshold": 0.5
}
```

---

## Local Dashboard

While running, the MCP client serves a read-only dashboard at `http://localhost:3333`:

```
┌─────────────────────────────────────────┐
│  Nomos — Local                           │
├─────────────────────────────────────────┤
│  Connected: ✓  http://10.0.0.5:8000     │
│  User: engineer                         │
│                                         │
│  Active project                         │
│  my-app  (550e8400-...)                 │
│                                         │
│  This session                           │
│  Searches: 12   Injections: 8           │
│  Artifacts submitted: 1                 │
│                                         │
│  Recent injections                      │
│  › Cursor-based pagination  0.91        │
│  › Payments module warning  0.76        │
│  › Auth middleware decision 0.68        │
└─────────────────────────────────────────┘
```

Useful for understanding what knowledge Nomos is injecting into your sessions.

---

## Offline Behavior

| State | Behavior |
|---|---|
| Server unreachable | Silent fallback — Claude works without context, no errors shown |
| No `.nomos.json` found | One-time warning at session start, then works without context |
| Token expired (401) | Prompts user to run `nomos login` |
| Search returns no results | Message passes through unchanged |

The client **never blocks** developer work due to connectivity issues.

---

## Protocol

All requests use HTTPS (or HTTP on internal networks). Timeout on search requests: **3 seconds** — if exceeded, the message passes through without context rather than blocking the developer.

Authentication: JWT Bearer token in every request header.

Token stored at `~/.config/nomos/config.json` with file permissions `0600` (owner read/write only).

See full protocol details in [mcp-protocol.md](mcp-protocol.md).

---

## Package Structure

```
nomos-mcp/
├── src/
│   ├── server.ts        # MCP server, tool registration
│   ├── tools/
│   │   ├── search.ts    # search_knowledge
│   │   ├── submit.ts    # submit_artifact
│   │   └── project.ts   # get_project_info
│   ├── hooks/
│   │   └── inject.ts    # inject-context (UserPromptSubmit)
│   ├── detector.ts      # .nomos.json tree walk
│   ├── api.ts           # HTTP client
│   ├── config.ts        # ~/.config/nomos/config.json
│   ├── ui/              # Local dashboard (localhost:3333)
│   └── cli/
│       ├── setup.ts     # nomos setup
│       ├── init.ts      # nomos init
│       └── login.ts     # nomos login
└── package.json
```
