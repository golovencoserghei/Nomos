import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from slugify import slugify
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.artifact import Artifact
from app.models.project import Project, ProjectMember
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectMemberAdd, ProjectMemberOut, ProjectOut, ProjectUpdate

router = APIRouter(prefix="/projects", tags=["projects"])


async def _get_project_or_404(db: AsyncSession, project_id: uuid.UUID) -> Project:
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.get("/", response_model=list[ProjectOut])
async def list_projects(db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    result = await db.execute(select(Project).order_by(Project.created_at.desc()))
    projects = result.scalars().all()
    out = []
    for p in projects:
        count_result = await db.execute(
            select(func.count()).where(Artifact.project_id == p.id, Artifact.status == "approved")
        )
        out.append(ProjectOut(
            id=p.id, name=p.name, slug=p.slug, description=p.description,
            created_at=p.created_at, artifact_count=count_result.scalar_one(),
        ))
    return out


@router.post("/", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
async def create_project(body: ProjectCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    slug = slugify(body.name)
    existing = await db.execute(select(Project).where(Project.slug == slug))
    if existing.scalar_one_or_none():
        slug = f"{slug}-{uuid.uuid4().hex[:6]}"
    project = Project(name=body.name, slug=slug, description=body.description)
    db.add(project)
    await db.flush()
    db.add(ProjectMember(project_id=project.id, user_id=current_user.id, role="admin"))
    await db.commit()
    await db.refresh(project)
    return ProjectOut(id=project.id, name=project.name, slug=project.slug, description=project.description, created_at=project.created_at, artifact_count=0)


@router.get("/{project_id}", response_model=ProjectOut)
async def get_project(project_id: uuid.UUID, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    project = await _get_project_or_404(db, project_id)
    count_result = await db.execute(
        select(func.count()).where(Artifact.project_id == project_id, Artifact.status == "approved")
    )
    return ProjectOut(
        id=project.id, name=project.name, slug=project.slug, description=project.description,
        created_at=project.created_at, artifact_count=count_result.scalar_one(),
    )


@router.patch("/{project_id}", response_model=ProjectOut)
async def update_project(project_id: uuid.UUID, body: ProjectUpdate, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    project = await _get_project_or_404(db, project_id)
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(project, field, value)
    await db.commit()
    await db.refresh(project)
    count_result = await db.execute(
        select(func.count()).where(Artifact.project_id == project_id, Artifact.status == "approved")
    )
    return ProjectOut(
        id=project.id, name=project.name, slug=project.slug, description=project.description,
        created_at=project.created_at, artifact_count=count_result.scalar_one(),
    )


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(project_id: uuid.UUID, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    project = await _get_project_or_404(db, project_id)
    await db.delete(project)
    await db.commit()


@router.get("/{project_id}/members", response_model=list[ProjectMemberOut])
async def list_members(project_id: uuid.UUID, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    result = await db.execute(
        select(ProjectMember).options(selectinload(ProjectMember.user)).where(ProjectMember.project_id == project_id)
    )
    members = result.scalars().all()
    return [
        ProjectMemberOut(id=m.id, user_id=m.user_id, username=m.user.username, role=m.role, joined_at=m.joined_at)
        for m in members
    ]


@router.post("/{project_id}/members", response_model=ProjectMemberOut, status_code=status.HTTP_201_CREATED)
async def add_member(project_id: uuid.UUID, body: ProjectMemberAdd, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    await _get_project_or_404(db, project_id)
    member = ProjectMember(project_id=project_id, user_id=body.user_id, role=body.role)
    db.add(member)
    await db.commit()
    await db.refresh(member)
    user_result = await db.execute(select(User).where(User.id == body.user_id))
    user = user_result.scalar_one()
    return ProjectMemberOut(id=member.id, user_id=member.user_id, username=user.username, role=member.role, joined_at=member.joined_at)
