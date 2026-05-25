# API Reference

Base URL: `http://your-server:8000/api/v1`

All endpoints (except `/auth/login`) require a JWT token:
```
Authorization: Bearer <access_token>
```

---

## Authentication

### POST `/auth/login`

Obtain a JWT access token.

**Request:**
```
Content-Type: application/x-www-form-urlencoded

username=user@company.com&password=secret
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

---

## Users

### GET `/users/me`

Get the currently authenticated user.

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "engineer@company.com",
  "username": "engineer",
  "is_active": true,
  "is_admin": false
}
```

### POST `/users/`

Create a new user (admin only).

**Request:**
```json
{
  "email": "newuser@company.com",
  "username": "newuser",
  "password": "secure-password"
}
```

---

## Projects

### GET `/projects/`

List all projects the current user has access to.

**Response:**
```json
[
  {
    "id": "uuid",
    "name": "My App",
    "slug": "my-app",
    "description": "Main product",
    "artifact_count": 42,
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

### POST `/projects/`

Create a new project.

**Request:**
```json
{
  "name": "My App",
  "slug": "my-app",
  "description": "Main product application"
}
```

### GET `/projects/{project_id}`

Get a single project by ID.

### PATCH `/projects/{project_id}`

Update project name or description.

### DELETE `/projects/{project_id}`

Delete a project (admin only).

### GET `/projects/{project_id}/members`

List project members and their roles.

**Response:**
```json
[
  {
    "user_id": "uuid",
    "username": "engineer",
    "role": "member"
  }
]
```

### POST `/projects/{project_id}/members`

Add a member to a project.

**Request:**
```json
{
  "user_id": "uuid",
  "role": "member"
}
```

Roles: `member` | `reviewer` | `admin`

---

## Artifacts

### GET `/artifacts/`

List artifacts with optional filters.

**Query params:**
| Param | Type | Description |
|---|---|---|
| `project_id` | UUID | Filter by project |
| `space_id` | UUID | Filter by space |
| `status` | string | `pending` `approved` `rejected` `archived` |
| `artifact_type` | string | `architecture` `warning` `precedent` etc. |
| `limit` | int | Default: 50, max: 200 |
| `offset` | int | Pagination offset |

**Response:**
```json
[
  {
    "id": "uuid",
    "title": "Why cursor-based pagination",
    "summary": "Switched in 2024 to fix consistency issues.",
    "artifact_type": "architecture",
    "tags": ["pagination", "api"],
    "status": "approved",
    "source": "session",
    "metrics": {
      "times_retrieved": 12,
      "usefulness_upvotes": 3
    },
    "created_at": "2024-11-15T09:00:00Z"
  }
]
```

### POST `/artifacts/`

Create a new artifact manually.

**Request:**
```json
{
  "title": "Why cursor-based pagination",
  "summary": "Offset pagination caused issues under load.",
  "content": "Full explanation...",
  "artifact_type": "architecture",
  "tags": ["pagination", "api", "performance"],
  "space_ids": ["uuid-space"],
  "source": "manual"
}
```

### GET `/artifacts/{artifact_id}`

Get a single artifact with full content.

### PATCH `/artifacts/{artifact_id}`

Update artifact fields. Partial updates supported.

**Request:**
```json
{
  "title": "Updated title",
  "tags": ["pagination", "api", "performance", "cursor"]
}
```

### DELETE `/artifacts/{artifact_id}`

Delete an artifact. Also removes from Qdrant.

### POST `/artifacts/{artifact_id}/review`

Approve or reject an artifact.

**Request:**
```json
{
  "decision": "approved",
  "comment": "Confirmed correct, I wrote this code."
}
```

`decision`: `approved` | `rejected`

On `approved`:
- Artifact status → `approved`
- Embedding generated → upserted to Qdrant
- Artifact becomes searchable

### POST `/artifacts/{artifact_id}/upvote`

Mark an artifact as useful. Increments `usefulness_upvotes` and positively signals confidence score.

### GET `/artifacts/{artifact_id}/reviews`

List all review decisions for an artifact.

**Response:**
```json
[
  {
    "id": "uuid",
    "reviewer_id": "uuid",
    "decision": "approved",
    "comment": "Confirmed",
    "created_at": "2024-11-15T10:00:00Z"
  }
]
```

---

## Search

### POST `/search/`

Semantic search across the knowledge base.

**Request:**
```json
{
  "query": "why do we use debounce in the search component",
  "project_id": "uuid",
  "limit": 5,
  "score_threshold": 0.5
}
```

| Field | Type | Default | Description |
|---|---|---|---|
| `query` | string | required | Natural language search query |
| `project_id` | UUID | required | Scope search to this project |
| `limit` | int | 5 | Max results to return |
| `score_threshold` | float | 0.5 | Minimum similarity score (0–1) |

**Response:**
```json
[
  {
    "artifact_id": "uuid",
    "title": "Debounce in SearchInput",
    "summary": "300ms debounce prevents excessive API calls during typing.",
    "content": "Full content...",
    "artifact_type": "architecture",
    "tags": ["search", "performance", "ux"],
    "score": 0.87
  }
]
```

Results are ordered by similarity score descending. Only `approved` artifacts are returned.

---

## Documents

### POST `/documents/upload`

Upload a document for AI processing. The system splits it into artifact drafts automatically.

**Request:**
```
Content-Type: multipart/form-data

file: <binary>
space_ids: ["uuid-space"]
```

Supported formats: `.txt`, `.md`, `.pdf`

**Response:**
```json
{
  "document_id": "uuid",
  "filename": "meeting-summary-2024-11.pdf",
  "status": "processing",
  "message": "Document queued for processing. Artifacts will appear in your review queue."
}
```

Processing is async. Check the Web UI for generated drafts.

---

## Health Check

### GET `/health`

Check if the service is running.

**Response:**
```json
{
  "status": "ok",
  "api_version": "1.0.0"
}
```

---

## Error Responses

All errors follow the same format:

```json
{
  "detail": "Human-readable error message"
}
```

| HTTP Status | Meaning |
|---|---|
| `400` | Bad request, invalid input |
| `401` | Missing or invalid token |
| `403` | Access denied to this resource |
| `404` | Resource not found |
| `422` | Validation error (see `detail` for field errors) |
| `429` | Rate limited |
| `500` | Internal server error |

---

## Versioning

All endpoints are under `/api/v1/`. Breaking changes will introduce `/api/v2/`. Previous versions are supported for a minimum of 3 months after a new version is released.
