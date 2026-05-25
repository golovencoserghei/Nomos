import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.artifact import Artifact
from app.models.user import User
from app.schemas.artifact import SearchRequest, SearchResult
from app.services import vector
from app.services.access import get_accessible_space_ids

router = APIRouter(prefix="/search", tags=["search"])


@router.post("/", response_model=list[SearchResult])
async def search(
    body: SearchRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # определяем пространства доступные этому пользователю
    accessible = await get_accessible_space_ids(db, current_user.id)

    # если запрос с конкретным space_id — проверяем что пользователь туда имеет доступ
    if body.space_id:
        if body.space_id not in accessible and not current_user.is_admin:
            return []
        search_spaces = [body.space_id]
    else:
        search_spaces = accessible

    hits = await vector.search_artifacts(
        query=body.query,
        allowed_space_ids=search_spaces,
        limit=body.limit,
        score_threshold=body.score_threshold,
    )
    if not hits:
        return []

    artifact_ids = [uuid.UUID(h["artifact_id"]) for h in hits]
    scores = {h["artifact_id"]: h["score"] for h in hits}

    result = await db.execute(select(Artifact).where(Artifact.id.in_(artifact_ids)))
    artifacts = {str(a.id): a for a in result.scalars().all()}

    now = datetime.now(timezone.utc)
    for a in artifacts.values():
        a.times_retrieved += 1
        a.last_retrieved_at = now
    await db.commit()

    return [
        SearchResult(
            artifact_id=a.id,
            title=a.title,
            summary=a.summary,
            content=a.content,
            artifact_type=a.artifact_type,
            tags=a.tags or [],
            score=scores[str(a.id)],
        )
        for a in sorted(artifacts.values(), key=lambda x: scores[str(x.id)], reverse=True)
    ]
