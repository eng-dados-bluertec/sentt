"""User CRUD - get by id or email; company loaded for auth context."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.user import User


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    """Find user by email (unique)."""
    q = select(User).where(User.email == email)
    result = await session.execute(q)
    return result.scalar_one_or_none()


async def get_user_by_id(
    session: AsyncSession,
    user_id: int,
    load_company: bool = True,
) -> User | None:
    """Get user by id; optionally load company for auth context."""
    q = select(User).where(User.id == user_id)
    if load_company:
        q = q.options(selectinload(User.company))
    result = await session.execute(q)
    return result.scalar_one_or_none()
