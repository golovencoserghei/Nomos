import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.space import artifact_spaces


class Artifact(Base):
    __tablename__ = "artifacts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    schema_version: Mapped[str] = mapped_column(String(16), default="1.0")

    author_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    project_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True, index=True)

    title: Mapped[str] = mapped_column(String(256), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    # architecture | precedent | warning | onboarding | agreement | other
    artifact_type: Mapped[str] = mapped_column(String(32), default="other")
    tags: Mapped[list] = mapped_column(JSON, default=list)

    # pending | approved | rejected | archived
    status: Mapped[str] = mapped_column(String(16), default="pending", index=True)

    # session | document | manual
    source: Mapped[str] = mapped_column(String(16), default="manual")
    source_document_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True)

    vector_id: Mapped[str | None] = mapped_column(String(64))

    times_retrieved: Mapped[int] = mapped_column(Integer, default=0)
    usefulness_upvotes: Mapped[int] = mapped_column(Integer, default=0)
    last_retrieved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    metadata_: Mapped[dict] = mapped_column("metadata", JSON, default=dict)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    author = relationship("User", back_populates="artifacts", foreign_keys=[author_id])
    project = relationship("Project", back_populates="artifacts", foreign_keys=[project_id])
    spaces = relationship("Space", secondary=artifact_spaces, back_populates="artifacts")
    reviews = relationship("ArtifactReview", back_populates="artifact", cascade="all, delete-orphan")
    source_document = relationship("Document", back_populates="artifacts", foreign_keys=[source_document_id])


class ArtifactReview(Base):
    __tablename__ = "artifact_reviews"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    artifact_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("artifacts.id", ondelete="CASCADE"), index=True)
    reviewer_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    decision: Mapped[str] = mapped_column(String(16), nullable=False)  # approved | rejected
    comment: Mapped[str | None] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    artifact = relationship("Artifact", back_populates="reviews")
    reviewer = relationship("User", back_populates="reviews")


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    uploaded_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    filename: Mapped[str] = mapped_column(String(256), nullable=False)
    content_text: Mapped[str] = mapped_column(Text, nullable=False)

    # pending | processing | done | failed
    processing_status: Mapped[str] = mapped_column(String(16), default="pending")
    suggested_space_ids: Mapped[list] = mapped_column(JSON, default=list)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    uploader = relationship("User", foreign_keys=[uploaded_by])
    artifacts = relationship("Artifact", back_populates="source_document", foreign_keys="Artifact.source_document_id")
