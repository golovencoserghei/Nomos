import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.space import Space, SpaceMember


async def get_accessible_space_ids(db: AsyncSession, user_id: uuid.UUID) -> list[uuid.UUID]:
    """Возвращает ID всех пространств доступных пользователю.

    Пространство доступно если:
    - visibility = 'public'  (доступно всем)
    - пользователь есть в space_members (любая роль)
    """
    result = await db.execute(
        select(Space.id).where(
            (Space.visibility == "public") |
            (Space.id.in_(
                select(SpaceMember.space_id).where(SpaceMember.user_id == user_id)
            ))
        )
    )
    return list(result.scalars().all())


async def get_user_space_role(db: AsyncSession, user_id: uuid.UUID, space_id: uuid.UUID) -> str | None:
    """Возвращает роль пользователя в пространстве, или None если нет доступа."""
    result = await db.execute(
        select(SpaceMember.role).where(
            SpaceMember.space_id == space_id,
            SpaceMember.user_id == user_id,
        )
    )
    return result.scalar_one_or_none()


async def can_access_space(db: AsyncSession, user_id: uuid.UUID, space_id: uuid.UUID, is_admin: bool = False) -> bool:
    if is_admin:
        return True
    result = await db.execute(
        select(Space).where(Space.id == space_id)
    )
    space = result.scalar_one_or_none()
    if not space:
        return False
    if space.visibility == "public":
        return True
    role = await get_user_space_role(db, user_id, space_id)
    return role is not None


async def can_review_in_space(db: AsyncSession, user_id: uuid.UUID, space_id: uuid.UUID, is_admin: bool = False) -> bool:
    if is_admin:
        return True
    role = await get_user_space_role(db, user_id, space_id)
    return role in ("reviewer", "admin")


async def can_manage_space(db: AsyncSession, user_id: uuid.UUID, space_id: uuid.UUID, is_admin: bool = False) -> bool:
    if is_admin:
        return True
    role = await get_user_space_role(db, user_id, space_id)
    return role == "admin"
