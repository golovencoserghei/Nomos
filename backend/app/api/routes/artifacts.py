import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.artifact import Artifact, ArtifactReview
from app.models.user import User
from app.schemas.artifact import ArtifactCreate, ArtifactOut, ArtifactReviewCreate, ArtifactReviewOut, ArtifactUpdate, ArtifactMetrics
from app.services import vector

router = APIRouter(prefix="/artifacts", tags=["artifacts"])


def _to_out(a: Artifact, author_username: str | None = None) -> ArtifactOut:
    return ArtifactOut(
        id=a.id,
        schema_version=a.schema_version,
        project_id=a.project_id,
        author_id=a.author_id,
        author_username=author_username,
        title=a.title,
        summary=a.summary,
        content=a.content,
        artifact_type=a.artifact_type,
        tags=a.tags or [],
        status=a.status,
        metrics=ArtifactMetrics(
            times_retrieved=a.times_retrieved,
            usefulness_upvotes=a.usefulness_upvotes,
            last_retrieved_at=a.last_retrieved_at,
        ),
        metadata_=a.metadata_ or {},
        created_at=a.created_at,
        updated_at=a.updated_at,
    )


async def _get_artifact_or_404(db: AsyncSession, artifact_id: uuid.UUID) -> Artifact:
    result = await db.execute(
        select(Artifact).options(selectinload(Artifact.author)).where(Artifact.id == artifact_id)
    )
    artifact = result.scalar_one_or_none()
    if not artifact:
        raise HTTPException(status_code=404, detail="Artifact not found")
    return artifact


@router.get("/", response_model=list[ArtifactOut])
async def list_artifacts(
    project_id: uuid.UUID | None = None,
    status: str | None = None,
    artifact_type: str | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    q = select(Artifact).options(selectinload(Artifact.author))
    if project_id:
        q = q.where(Artifact.project_id == project_id)
    if status:
        q = q.where(Artifact.status == status)
    if artifact_type:
        q = q.where(Artifact.artifact_type == artifact_type)
    q = q.order_by(Artifact.created_at.desc())
    result = await db.execute(q)
    artifacts = result.scalars().all()
    return [_to_out(a, a.author.username if a.author else None) for a in artifacts]


@router.post("/", response_model=ArtifactOut, status_code=status.HTTP_201_CREATED)
async def create_artifact(
    project_id: uuid.UUID,
    body: ArtifactCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    artifact = Artifact(
        project_id=project_id,
        author_id=current_user.id,
        title=body.title,
        summary=body.summary,
        content=body.content,
        artifact_type=body.artifact_type,
        tags=body.tags,
        metadata_=body.metadata_,
        status="pending",
    )
    db.add(artifact)
    await db.commit()
    await db.refresh(artifact)
    return _to_out(artifact, current_user.username)


@router.get("/{artifact_id}", response_model=ArtifactOut)
async def get_artifact(artifact_id: uuid.UUID, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    artifact = await _get_artifact_or_404(db, artifact_id)
    return _to_out(artifact, artifact.author.username if artifact.author else None)


@router.patch("/{artifact_id}", response_model=ArtifactOut)
async def update_artifact(
    artifact_id: uuid.UUID,
    body: ArtifactUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    artifact = await _get_artifact_or_404(db, artifact_id)
    if artifact.status == "approved":
        raise HTTPException(status_code=400, detail="Cannot edit approved artifact")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(artifact, field, value)
    await db.commit()
    await db.refresh(artifact)
    return _to_out(artifact, artifact.author.username if artifact.author else None)


@router.delete("/{artifact_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_artifact(artifact_id: uuid.UUID, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    artifact = await _get_artifact_or_404(db, artifact_id)
    if artifact.vector_id:
        await vector.delete_artifact(artifact.id)
    await db.delete(artifact)
    await db.commit()


@router.post("/{artifact_id}/review", response_model=ArtifactReviewOut, status_code=status.HTTP_201_CREATED)
async def review_artifact(
    artifact_id: uuid.UUID,
    body: ArtifactReviewCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if body.decision not in ("approved", "rejected"):
        raise HTTPException(status_code=400, detail="decision must be 'approved' or 'rejected'")

    artifact = await _get_artifact_or_404(db, artifact_id)
    if artifact.status != "pending":
        raise HTTPException(status_code=400, detail=f"Artifact is already {artifact.status}")
    if artifact.author_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot review your own artifact")

    review = ArtifactReview(
        artifact_id=artifact_id,
        reviewer_id=current_user.id,
        decision=body.decision,
        comment=body.comment,
    )
    db.add(review)
    artifact.status = body.decision

    if body.decision == "approved":
        search_text = f"{artifact.title}\n{artifact.summary}\n{artifact.content}"
        vector_id = await vector.upsert_artifact(artifact.id, artifact.project_id, search_text)
        artifact.vector_id = vector_id

    await db.commit()
    await db.refresh(review)
    return ArtifactReviewOut(
        id=review.id,
        artifact_id=review.artifact_id,
        reviewer_id=review.reviewer_id,
        reviewer_username=current_user.username,
        decision=review.decision,
        comment=review.comment,
        created_at=review.created_at,
    )


@router.get("/{artifact_id}/reviews", response_model=list[ArtifactReviewOut])
async def list_reviews(artifact_id: uuid.UUID, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    result = await db.execute(
        select(ArtifactReview).options(selectinload(ArtifactReview.reviewer)).where(ArtifactReview.artifact_id == artifact_id)
    )
    reviews = result.scalars().all()
    return [
        ArtifactReviewOut(
            id=r.id,
            artifact_id=r.artifact_id,
            reviewer_id=r.reviewer_id,
            reviewer_username=r.reviewer.username if r.reviewer else None,
            decision=r.decision,
            comment=r.comment,
            created_at=r.created_at,
        )
        for r in reviews
    ]


@router.post("/{artifact_id}/upvote", response_model=ArtifactOut)
async def upvote_artifact(artifact_id: uuid.UUID, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    artifact = await _get_artifact_or_404(db, artifact_id)
    artifact.usefulness_upvotes += 1
    await db.commit()
    await db.refresh(artifact)
    return _to_out(artifact, artifact.author.username if artifact.author else None)
