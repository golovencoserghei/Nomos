import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, Table, Column, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


# many-to-many: artifact ↔ space
artifact_spaces = Table(
    "artifact_spaces",
    Base.metadata,
    Column("artifact_id", UUID(as_uuid=True), ForeignKey("artifacts.id", ondelete="CASCADE"), primary_key=True),
    Column("space_id", UUID(as_uuid=True), ForeignKey("spaces.id", ondelete="CASCADE"), primary_key=True),
)


class Space(Base):
    __tablename__ = "spaces"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    slug: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text)

    # project | partner | support | management | other
    space_type: Mapped[str] = mapped_column(String(32), default="project")

    # public  — виден всем аутентифицированным пользователям
    # private — только участники из space_members
    visibility: Mapped[str] = mapped_column(String(16), default="private")

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    artifacts = relationship("Artifact", secondary=artifact_spaces, back_populates="spaces")
    members = relationship("SpaceMember", back_populates="space", cascade="all, delete-orphan")


class SpaceMember(Base):
    __tablename__ = "space_members"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    space_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("spaces.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)

    # viewer  — только читает артефакты
    # member  — читает + создаёт артефакты
    # reviewer — может апрувить / отклонять
    # admin   — управляет пространством и участниками
    role: Mapped[str] = mapped_column(String(16), default="member")

    joined_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    space = relationship("Space", back_populates="members")
    user = relationship("User", back_populates="space_members")
