"""Company CRUD - get by id (for auth context)."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.company import Company


async def get_company_by_id(session: AsyncSession, company_id: int) -> Company | None:
    """Get company by id."""
    result = await session.execute(select(Company).where(Company.id == company_id))
    return result.scalar_one_or_none()
