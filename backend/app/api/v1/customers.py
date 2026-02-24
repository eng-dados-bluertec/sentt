"""Customers API - CRUD and list; all company-scoped from JWT."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import CurrentCompany
from app.core.database import get_db
from app.crud import customer as crud
from app.models.user import User
from app.models.company import Company
from app.schemas.customer import CustomerCreate, CustomerResponse, CustomerUpdate
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


@router.get("", response_model=list[CustomerResponse])
async def list_customers(
    session: Annotated[AsyncSession, Depends(get_db)],
    company: CurrentCompany,
    segmentation: str | None = Query(None, description="Filter by segmentation"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
):
    """List customers for current company; optional segmentation filter."""
    customers = await crud.get_customers(
        session, company.id, segmentation=segmentation, skip=skip, limit=limit
    )
    return [
        CustomerResponse(
            id=c.id,
            company_id=c.company_id,
            name=c.name,
            phone_number=c.phone_number,
            segmentation=c.segmentation,
        )
        for c in customers
    ]


@router.get("/estimated-recipients")
async def estimated_recipients(
    session: Annotated[AsyncSession, Depends(get_db)],
    company: CurrentCompany,
    segmentation: str | None = Query(None, description="Filter by segmentation; empty = all"),
):
    """Count customers matching audience (for campaign builder). Company-scoped."""
    count = await crud.count_customers(session, company.id, segmentation=segmentation)
    return {"count": count}


@router.post("", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
async def create_customer(
    session: Annotated[AsyncSession, Depends(get_db)],
    company: CurrentCompany,
    body: CustomerCreate,
):
    """Create customer for current company."""
    customer = await crud.create_customer(
        session,
        company.id,
        name=body.name,
        phone_number=body.phone_number,
        segmentation=body.segmentation,
    )
    await session.commit()
    return CustomerResponse(
        id=customer.id,
        company_id=customer.company_id,
        name=customer.name,
        phone_number=customer.phone_number,
        segmentation=customer.segmentation,
    )


@router.get("/{customer_id}", response_model=CustomerResponse)
async def get_customer(
    session: Annotated[AsyncSession, Depends(get_db)],
    company: CurrentCompany,
    customer_id: int,
):
    """Get customer by id; must belong to current company."""
    customer = await crud.get_customer_by_id(session, customer_id, company.id)
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    return CustomerResponse(
        id=customer.id,
        company_id=customer.company_id,
        name=customer.name,
        phone_number=customer.phone_number,
        segmentation=customer.segmentation,
    )


@router.patch("/{customer_id}", response_model=CustomerResponse)
async def update_customer(
    session: Annotated[AsyncSession, Depends(get_db)],
    company: CurrentCompany,
    customer_id: int,
    body: CustomerUpdate,
):
    """Update customer; must belong to current company."""
    customer = await crud.update_customer(
        session,
        customer_id,
        company.id,
        name=body.name,
        phone_number=body.phone_number,
        segmentation=body.segmentation,
    )
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    await session.commit()
    return CustomerResponse(
        id=customer.id,
        company_id=customer.company_id,
        name=customer.name,
        phone_number=customer.phone_number,
        segmentation=customer.segmentation,
    )


@router.delete("/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_customer(
    session: Annotated[AsyncSession, Depends(get_db)],
    company: CurrentCompany,
    customer_id: int,
):
    """Delete customer; must belong to current company."""
    deleted = await crud.delete_customer(session, customer_id, company.id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    await session.commit()
