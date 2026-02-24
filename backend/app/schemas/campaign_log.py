"""CampaignLog response schema."""
from pydantic import BaseModel


class CampaignLogResponse(BaseModel):
    id: int
    campaign_id: int
    customer_id: int
    message_id: str | None
    status: str
    error_message: str | None

    model_config = {"from_attributes": True}
