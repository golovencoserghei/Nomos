import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel


class ArtifactCreate(BaseModel):
    title: str
    summary: str
    content: str
    artifact_type: str = "other"
    tags: list[str] = []
    metadata_: dict[str, Any] = {}


class ArtifactUpdate(BaseModel):
    title: str | None = None
    summary: str | None = None
    content: str | None = None
    artifact_type: str | None = None
    tags: list[str] | None = None
    metadata_: dict[str, Any] | None = None


class ArtifactMetrics(BaseModel):
    times_retrieved: int
    usefulness_upvotes: int
    last_retrieved_at: datetime | None

    model_config = {"from_attributes": True}


class ArtifactOut(BaseModel):
    id: uuid.UUID
    schema_version: str
    project_id: uuid.UUID
    author_id: uuid.UUID | None
    author_username: str | None = None

    title: str
    summary: str
    content: str
    artifact_type: str
    tags: list[str]
    status: str

    metrics: ArtifactMetrics
    metadata_: dict[str, Any]

    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ArtifactReviewCreate(BaseModel):
    decision: str  # approved | rejected
    comment: str | None = None


class ArtifactReviewOut(BaseModel):
    id: uuid.UUID
    artifact_id: uuid.UUID
    reviewer_id: uuid.UUID | None
    reviewer_username: str | None = None
    decision: str
    comment: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class SearchRequest(BaseModel):
    query: str
    project_id: uuid.UUID
    limit: int = 5
    score_threshold: float = 0.5


class SearchResult(BaseModel):
    artifact_id: uuid.UUID
    title: str
    summary: str
    content: str
    artifact_type: str
    tags: list[str]
    score: float
