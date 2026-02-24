"""Insert mock customers into an existing company. Run after DB is up and at least one company exists."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select

from app.core.database import async_session_factory
from app.models.company import Company
from app.models.customer import Customer

# Mock customers: (name, phone_suffix, segmentation)
MOCK_CUSTOMERS = [
    ("Cliente Teste A", "2001", "vip"),
    ("Cliente Teste B", "2002", "newsletter"),
    ("Cliente Teste C", "2003", "promo"),
    ("Cliente Teste D", "2004", "vip"),
    ("Cliente Teste E", "2005", None),
    ("Cliente Teste F", "2006", "cliente"),
    ("Cliente Teste G", "2007", "newsletter"),
    ("Cliente Teste H", "2008", "vip"),
    ("Cliente Teste I", "2009", "promo"),
    ("Cliente Teste J", "2010", "newsletter"),
]


async def seed_mock_customers(company_name: str | None = None) -> None:
    """Add MOCK_CUSTOMERS to the first company, or to the company with given name."""
    async with async_session_factory() as session:
        if company_name:
            r = await session.execute(select(Company).where(Company.name == company_name))
        else:
            r = await session.execute(select(Company).order_by(Company.id).limit(1))
        company = r.scalar_one_or_none()
        if not company:
            print("No company found. Run seed_demo first to create a company.")
            return
        for name, suffix, segmentation in MOCK_CUSTOMERS:
            phone = f"+551199999{suffix}"
            session.add(
                Customer(
                    company_id=company.id,
                    name=name,
                    phone_number=phone,
                    segmentation=segmentation,
                )
            )
        await session.commit()
        print(f"Inserted {len(MOCK_CUSTOMERS)} mock customers into company '{company.name}' (id={company.id}).")


if __name__ == "__main__":
    # Optional: pass company name as first arg, e.g. python -m scripts.seed_customers_mock "Demo Company"
    name = sys.argv[1] if len(sys.argv) > 1 else None
    asyncio.run(seed_mock_customers(company_name=name))
