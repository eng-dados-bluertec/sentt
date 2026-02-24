"""Company schemas - for GET /companies/me."""
from pydantic import BaseModel


class CompanyResponse(BaseModel):
    id: int
    name: str
    whatsapp_business_id: str | None
    phone_number_id: str | None

    model_config = {"from_attributes": True}
