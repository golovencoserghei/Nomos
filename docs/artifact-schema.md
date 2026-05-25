# Artifact Schema

An **artifact** is the fundamental unit of knowledge in Nomos. It represents a single, self-contained piece of information — an architectural decision, a warning, a past incident, an onboarding note, or a business agreement.

---

## Full Schema

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "schema_version": "1.0",

  "title": "Why we use cursor-based pagination",
  "summary": "Offset pagination caused inconsistent results at high load. Switched to cursor-based in 2024.",
  "content": "Full explanation, 300–600 tokens...",

  "artifact_type": "architecture",
  "spaces": ["uuid-project-my-app", "uuid-space-api-team"],
  "tags": ["pagination", "api", "performance"],

  "status": "approved",
  "source": "session",
  "source_document_id": null,
  "source_ref": "github.com/org/repo/pull/342",

  "author_id": "uuid-user",
  "owner_id": "uuid-owner",

  "ttl_level": null,
  "ttl_expires_at": null,
  "confidence_score": 0.95,

  "related_modules": ["api-gateway", "search"],
  "related_partners": [],

  "metrics": {
    "times_retrieved": 12,
    "usefulness_upvotes": 3,
    "last_retrieved_at": "2026-05-20T14:32:00Z"
  },

  "metadata": {},

  "created_at": "2024-11-15T09:00:00Z",
  "updated_at": "2026-05-20T14:32:00Z"
}
```

---

## Field Reference

### Core Fields

| Field | Type | Description |
|---|---|---|
| `id` | UUID | Unique identifier |
| `schema_version` | string | Schema version for backwards compatibility |
| `title` | string | Short, descriptive title (used in search results) |
| `summary` | string | 1–2 sentence summary shown in previews |
| `content` | string | Full artifact body, 300–600 tokens |

### Classification

| Field | Type | Values | Description |
|---|---|---|---|
| `artifact_type` | enum | see below | What kind of knowledge this is |
| `spaces` | UUID[] | — | Which spaces this artifact belongs to |
| `tags` | string[] | — | Free-form tags for filtering and search |
| `related_modules` | string[] | — | Code modules this artifact concerns |
| `related_partners` | string[] | — | Business partners affected |

### Lifecycle

| Field | Type | Values | Description |
|---|---|---|---|
| `status` | enum | `pending` `approved` `rejected` `archived` | Current state |
| `ttl_level` | enum | `critical` `architecture` `observation` `null` | Expiry urgency |
| `ttl_expires_at` | datetime / null | — | When draft auto-archives if not approved |
| `confidence_score` | float | 0.0–1.0 | Decreases when related code changes |

### Provenance

| Field | Type | Values | Description |
|---|---|---|---|
| `source` | enum | see below | How this artifact entered the system |
| `source_document_id` | UUID / null | — | Parent document if created by pipeline |
| `source_ref` | string / null | — | External reference (PR URL, ticket ID) |
| `author_id` | UUID / null | — | User who created or triggered creation |
| `owner_id` | UUID / null | — | Domain owner responsible for review |

---

## `artifact_type` Values

Choose the type that best describes **what role this knowledge plays**.

### `architecture`
A technical decision about how the system is built. Explains the *why* behind a design choice.

```json
{
  "artifact_type": "architecture",
  "title": "Why we use cursor-based pagination",
  "content": "We switched from offset to cursor-based pagination in Q3 2024 after load testing showed offset pagination producing duplicate results under concurrent writes. The cursor field is the created_at + id composite..."
}
```

### `warning`
A known footgun, fragile area, or something that has caused problems before. **Critical for PR analysis.**

```json
{
  "artifact_type": "warning",
  "title": "Payments module: always flush cache after price update",
  "content": "The payments service caches product prices for 5 minutes. If you update prices without calling invalidateProductCache(), the old price will be charged to customers. This caused the INCIDENT-2024-089 outage..."
}
```

### `precedent`
A past decision or incident that provides context for future choices.

```json
{
  "artifact_type": "precedent",
  "title": "INCIDENT-2024-089: payment cache invalidation failure",
  "content": "On Nov 12 2024, a price update deployed at 14:00 caused 340 customers to be charged the old price for 5 minutes. Root cause: cache not invalidated. Fix: added cache invalidation to the price update service..."
}
```

### `onboarding`
Information for new team members joining a project or area.

```json
{
  "artifact_type": "onboarding",
  "title": "Getting started with the billing system",
  "content": "The billing system talks to three external services: Stripe, our internal pricing engine, and the invoice generator. Before making changes, you need access to: the billing-dev Stripe account, read access to the pricing-engine repo..."
}
```

### `agreement`
A business or technical decision agreed upon with a partner, client, or stakeholder.

```json
{
  "artifact_type": "agreement",
  "title": "SLA with Partner ABC: 99.9% uptime on payments API",
  "content": "Agreed in the 2024-Q3 contract renewal. Partner ABC requires 99.9% uptime on /api/payments/* endpoints. Downtime window: max 4.3h/month. Breach triggers a penalty of 10% monthly fee..."
}
```

### `other`
Anything that doesn't fit the above categories.

---

## `status` Lifecycle

```
                    ┌─────────┐
         created ──►│ pending │
                    └────┬────┘
                         │
              ┌──────────┼──────────┐
              │          │          │
              ▼          ▼          ▼
         ┌──────────┐  ┌──────┐  ┌──────────┐
         │ approved │  │      │  │ archived │◄── TTL expired
         └──────────┘  │reject│  └──────────┘
              │        └──────┘
              │ (vector indexed,
              │  searchable)
              ▼
         can be re-archived
         if confidence_score drops
```

**Rules:**
- Only `approved` artifacts are indexed in Qdrant and returned by search
- `rejected` artifacts are kept for audit but not searchable
- `archived` can happen via: TTL expiry, manual action, or confidence decay
- `archived` artifacts can be reviewed and re-approved

---

## `source` Values

| Source | When used |
|---|---|
| `session` | Developer used `/summarize-session` in Claude Code |
| `document` | Admin uploaded a file (PDF, meeting notes, spec) |
| `manual` | Created directly via API or Web UI |
| `github_pr` | Auto-generated from a merged PR |
| `github_commit` | Auto-generated from a commit message |
| `jira_ticket` | Auto-generated from a Jira/Linear ticket |
| `meeting` | Transcribed from a meeting recording |

---

## TTL Levels

TTL applies only to auto-generated drafts (status: `pending`). Manually created and document-upload artifacts default to `ttl_level: null`.

| Level | TTL | Used for | Owner notification |
|---|---|---|---|
| `critical` | **7 days** | Production incidents, hotfixes | Immediate push |
| `architecture` | **30 days** | ADRs, design decisions | Weekly digest |
| `observation` | **14 days** | Patterns, small notes | Silent expiry |
| `null` | Never | Manual entries, uploaded docs | — |

When `ttl_expires_at` is reached and status is still `pending`:
- Status changes to `archived`
- `auto_archived_reason: "ttl_expired"` is set in `metadata`
- Logged as a signal: "this information was not considered important enough to keep"

---

## Confidence Score

`confidence_score` (0.0–1.0) reflects how likely an artifact is still accurate.

| Score | Meaning |
|---|---|
| 0.9–1.0 | Recently verified or created |
| 0.7–0.9 | Probably still accurate |
| 0.4–0.7 | Related code has changed — may need review |
| < 0.4 | Likely outdated — surfaced for re-validation |

Score decays automatically when:
- A file in `related_modules` is changed in a merged PR
- Time passes without retrieval (slow decay)

Score increases when:
- An owner re-validates the artifact
- A developer upvotes it (usefulness signal)
