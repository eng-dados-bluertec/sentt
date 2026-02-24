"""Customer CRUD - all queries scoped by company_id."""
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.customer import Customer


async def get_customers(
    session: AsyncSession,
    company_id: int,
    *,
    segmentation: str | None = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Customer]:
    """List customers for company; optional filter by segmentation."""
    q = select(Customer).where(Customer.company_id == company_id)
    if segmentation:
        q = q.where(Customer.segmentation == segmentation)
    q = q.offset(skip).limit(limit)
    result = await session.execute(q)
    return list(result.scalars().all())


async def count_customers(
    session: AsyncSession,
    company_id: int,
    *,
    segmentation: str | None = None,
) -> int:
    """Count customers for company; optional filter by segmentation."""
    q = select(func.count(Customer.id)).where(Customer.company_id == company_id)
    if segmentation:
        q = q.where(Customer.segmentation == segmentation)
    result = await session.execute(q)
    return result.scalar() or 0


async def get_customer_by_id(session: AsyncSession, customer_id: int, company_id: int) -> Customer | None:
    """Get one customer by id; must belong to company."""
    q = select(Customer).where(Customer.id == customer_id, Customer.company_id == company_id)
    result = await session.execute(q)
    return result.scalar_one_or_none()


async def create_customer(
    session: AsyncSession,
    company_id: int,
    *,
    name: str,
    phone_number: str,
    segmentation: str | None = None,
) -> Customer:
    """Create a customer for the company."""
    customer = Customer(
        company_id=company_id,
        name=name,
        phone_number=phone_number,
        segmentation=segmentation,
    )
    session.add(customer)
    await session.flush()
    return customer


async def update_customer(
    session: AsyncSession,
    customer_id: int,
    company_id: int,
    *,
    name: str | None = None,
    phone_number: str | None = None,
    segmentation: str | None = None,
) -> Customer | None:
    """Update customer; must belong to company. Returns updated customer or None."""
    customer = await get_customer_by_id(session, customer_id, company_id)
    if not customer:
        return None
    if name is not None:
        customer.name = name
    if phone_number is not None:
        customer.phone_number = phone_number
    if segmentation is not None:
        customer.segmentation = segmentation
    await session.flush()
    return customer


async def delete_customer(
    session: AsyncSession,
    customer_id: int,
    company_id: int,
) -> bool:
    """Delete customer; must belong to company. Returns True if deleted."""
    customer = await get_customer_by_id(session, customer_id, company_id)
    if not customer:
        return False
    await session.delete(customer)
    await session.flush()
    return True
