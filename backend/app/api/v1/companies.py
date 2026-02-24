"""Companies API - GET /companies/me (current company from JWT)."""
from fastapi import APIRouter

from app.api.deps import CurrentCompany
from app.schemas.company import CompanyResponse

router = APIRouter()


@router.get("/me", response_model=CompanyResponse)
async def get_current_company(company: CurrentCompany):
    """Return current company info (from JWT). For UI display only."""
    return CompanyResponse(
        id=company.id,
        name=company.name,
        whatsapp_business_id=company.whatsapp_business_id,
        phone_number_id=company.phone_number_id,
    )
