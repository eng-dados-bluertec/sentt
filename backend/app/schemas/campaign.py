"""Campaign request/response schemas."""
from datetime import datetime
from pydantic import BaseModel


class CampaignCreate(BaseModel):
    name: str
    template_name: str
    template_variables: dict | None = None
    media_url: str | None = None
    audience_segmentation: str | None = None  # null = all contacts


class CampaignUpdate(BaseModel):
    name: str | None = None
    template_name: str | None = None
    template_variables: dict | None = None
    media_url: str | None = None
    audience_segmentation: str | None = None


class CampaignResponse(BaseModel):
    id: int
    company_id: int
    name: str
    status: str
    template_name: str
    template_variables: dict | None
    media_url: str | None
    audience_segmentation: str | None
    created_at: datetime | None
    updated_at: datetime | None

    model_config = {"from_attributes": True}


class EstimatedRecipientsResponse(BaseModel):
    count: int
