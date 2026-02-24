"""Seed demo data: Demo Company + Bluer Tecnologia (company + user), customers. Idempotent."""
import asyncio
import sys
from pathlib import Path

# Ensure app is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select

from app.core.database import async_session_factory
from app.core.security import hash_password
from app.models.company import Company
from app.models.user import User
from app.models.customer import Customer
from app.models.user import UserRole

DEMO_EMAIL = "demo@example.com"
DEMO_PASSWORD = "demo123"

# Bluer Tecnologia LTDA – CNPJ 44.465.955/0001-90 (for tests)
BLUER_COMPANY_NAME = "BLUER TECNOLOGIA LTDA"
BLUER_EMAIL = "renan.moraes@bluertec.com.br"
BLUER_PASSWORD = "Rmoraes4!"


async def seed_demo_company(session) -> None:
    """Seed Demo Company + demo@example.com + 3 customers. Idempotent."""
    r = await session.execute(select(User).where(User.email == DEMO_EMAIL))
    if r.scalar_one_or_none():
        print("Demo user already exists, skip demo seed.")
        return
    company = Company(
        name="Demo Company",
        whatsapp_business_id=None,
        api_token=None,
        phone_number_id=None,
    )
    session.add(company)
    await session.flush()
    user = User(
        company_id=company.id,
        email=DEMO_EMAIL,
        password_hash=hash_password(DEMO_PASSWORD),
        role=UserRole.ADMIN,
        phone_number=None,
    )
    session.add(user)
    await session.flush()
    demo_customers = [
        ("Alice", "+5511999990001", "vip"),
        ("Bob", "+5511999990002", "newsletter"),
        ("Carol", "+5511999990003", None),
        ("Diego Silva", "+5511999990004", "vip"),
        ("Elena Costa", "+5511999990005", "promo"),
        ("Fernando Lima", "+5511999990006", "cliente"),
        ("Giulia Santos", "+5511999990007", "vip"),
        ("Henrique Oliveira", "+5511999990008", None),
        ("Isabela Rocha", "+5511999990009", "newsletter"),
        ("João Pereira", "+5511999990010", "promo"),
    ]
    for name, phone, segmentation in demo_customers:
        session.add(
            Customer(company_id=company.id, name=name, phone_number=phone, segmentation=segmentation)
        )
    print(f"Seeded: company 'Demo Company', user {DEMO_EMAIL} / {DEMO_PASSWORD}, {len(demo_customers)} customers.")


async def seed_bluer(session) -> None:
    """Seed BLUER TECNOLOGIA LTDA + Renan Moraes. Idempotent."""
    r = await session.execute(select(User).where(User.email == BLUER_EMAIL))
    if r.scalar_one_or_none():
        print("Bluer user already exists, skip Bluer seed.")
        return
    company = Company(
        name=BLUER_COMPANY_NAME,
        whatsapp_business_id=None,
        api_token=None,
        phone_number_id=None,
    )
    session.add(company)
    await session.flush()
    user = User(
        company_id=company.id,
        email=BLUER_EMAIL,
        password_hash=hash_password(BLUER_PASSWORD),
        role=UserRole.ADMIN,
        phone_number=None,
    )
    session.add(user)
    await session.flush()
    bluer_customers = [
        ("Contato Bluer 1", "+5511988881001", "cliente"),
        ("Contato Bluer 2", "+5511988881002", "vip"),
        ("Maria Bluer", "+5511988881003", "newsletter"),
        ("Pedro Bluer", "+5511988881004", "vip"),
        ("Ana Bluer", "+5511988881005", "promo"),
        ("Lucas Bluer", "+5511988881006", None),
        ("Carla Bluer", "+5511988881007", "cliente"),
    ]
    for name, phone, segmentation in bluer_customers:
        session.add(
            Customer(company_id=company.id, name=name, phone_number=phone, segmentation=segmentation)
        )
    print(f"Seeded: company '{BLUER_COMPANY_NAME}', user {BLUER_EMAIL} / {BLUER_PASSWORD}, {len(bluer_customers)} customers.")


async def seed() -> None:
    async with async_session_factory() as session:
        await seed_demo_company(session)
        await seed_bluer(session)
        await session.commit()


if __name__ == "__main__":
    asyncio.run(seed())
