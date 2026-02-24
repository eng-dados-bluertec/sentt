"""
Seed customers from data/empresas.csv into PostgreSQL.

CSV format: semicolon-delimited, no header. Column index 1 = name (empresa/person).
Adds a mock phone per row: +55119 + 8 digits derived from row number (deterministic).

Usage (from backend/ with venv):
  python3 -m scripts.seed_from_empresas_csv [--limit N] [--company "Name"] [--csv path]
  --limit N    max rows to insert (default 10000; use 0 or omit for all)
  --company    target company name (default: first company)
  --csv        path to CSV (default: ../../data/empresas.csv from backend/)
  --batch      commit every N rows (default 5000)
"""
import argparse
import asyncio
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select

from app.core.database import async_session_factory
from app.models.company import Company
from app.models.customer import Customer

# Customer.name max length
NAME_MAX_LEN = 255


def mock_phone_for_row(row_index: int) -> str:
    """Deterministic mock Brazilian-style phone: +55119 + 8 digits from row index."""
    # Use row index to get 8 digits (avoid collision with seed_demo phones 9999xxx)
    suffix = (90000000 + (row_index % 10_000_000)) % 100_000_000
    return f"+55119{suffix:08d}"


def iter_csv_rows(csv_path: Path, limit: int | None):
    """Yield (name, phone) from CSV. name from column 1, phone mocked from row index."""
    with open(csv_path, newline="", encoding="utf-8", errors="replace") as f:
        reader = csv.reader(f, delimiter=";", quotechar='"')
        for i, row in enumerate(reader):
            if limit is not None and i >= limit:
                return
            if len(row) < 2:
                continue
            name = (row[1] or "").strip()
            if not name:
                continue
            if len(name) > NAME_MAX_LEN:
                name = name[:NAME_MAX_LEN]
            phone = mock_phone_for_row(i)
            yield (name, phone)


async def seed_from_csv(
    csv_path: Path,
    company_name: str | None,
    limit: int = 10_000,
    batch_size: int = 5_000,
) -> None:
    """Read CSV and insert customers in batches. company_name=None uses first company."""
    async with async_session_factory() as session:
        if company_name:
            r = await session.execute(select(Company).where(Company.name == company_name))
        else:
            r = await session.execute(select(Company).order_by(Company.id).limit(1))
        company = r.scalar_one_or_none()
        if not company:
            print("No company found. Run seed_demo first.")
            return
        effective_limit = None if limit == 0 else limit
        total = 0
        batch: list[tuple[str, str]] = []
        for name, phone in iter_csv_rows(csv_path, effective_limit):
            batch.append((name, phone))
            if len(batch) >= batch_size:
                for n, p in batch:
                    session.add(
                        Customer(
                            company_id=company.id,
                            name=n,
                            phone_number=p,
                            segmentation=None,
                        )
                    )
                await session.commit()
                total += len(batch)
                print(f"  committed {total} customers so far...")
                batch = []
        if batch:
            for n, p in batch:
                session.add(
                    Customer(
                        company_id=company.id,
                        name=n,
                        phone_number=p,
                        tags=[],
                    )
                )
            await session.commit()
            total += len(batch)
        print(f"Inserted {total} customers into company '{company.name}' (id={company.id}).")


def main() -> None:
    default_csv = Path(__file__).resolve().parent.parent.parent / "data" / "empresas.csv"
    ap = argparse.ArgumentParser(description="Seed customers from empresas.csv (mock phone)")
    ap.add_argument("--limit", type=int, default=10_000, help="Max rows (0 = all). Default 10000.")
    ap.add_argument("--company", type=str, default=None, help="Company name (default: first)")
    ap.add_argument("--csv", type=Path, default=default_csv, help=f"CSV path (default: {default_csv})")
    ap.add_argument("--batch", type=int, default=5_000, help="Commit every N rows (default 5000)")
    args = ap.parse_args()
    if not args.csv.exists():
        print(f"CSV not found: {args.csv}")
        sys.exit(1)
    try:
        asyncio.run(
            seed_from_csv(
                csv_path=args.csv,
                company_name=args.company,
                limit=args.limit,
                batch_size=args.batch,
            )
        )
    except ConnectionRefusedError as e:
        print("Database connection refused. Ensure PostgreSQL is running and DATABASE_URL is set.")
        print("If Postgres is in Docker (host port 5433): export DATABASE_URL=postgresql+asyncpg://sentt:sentt@localhost:5433/sentt")
        sys.exit(1)


if __name__ == "__main__":
    main()
