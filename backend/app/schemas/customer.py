"""Customer request/response schemas."""
from pydantic import BaseModel


class CustomerCreate(BaseModel):
    name: str
    phone_number: str
    segmentation: str | None = None


class CustomerUpdate(BaseModel):
    name: str | None = None
    phone_number: str | None = None
    segmentation: str | None = None


class CustomerResponse(BaseModel):
    id: int
    company_id: int
    name: str
    phone_number: str
    segmentation: str | None

    model_config = {"from_attributes": True}
