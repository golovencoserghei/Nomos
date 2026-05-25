import uuid
from datetime import datetime

from pydantic import BaseModel


class ProjectCreate(BaseModel):
    name: str
    description: str | None = None


class ProjectUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class ProjectOut(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    description: str | None
    created_at: datetime
    artifact_count: int = 0

    model_config = {"from_attributes": True}


class ProjectMemberAdd(BaseModel):
    user_id: uuid.UUID
    role: str = "member"


class ProjectMemberOut(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    username: str
    role: str
    joined_at: datetime

    model_config = {"from_attributes": True}
