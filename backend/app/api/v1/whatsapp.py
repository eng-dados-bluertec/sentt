"""WhatsApp API - list templates for template picker (company token)."""
from fastapi import APIRouter

from app.api.deps import CurrentCompany
from app.services.whatsapp import list_templates

router = APIRouter()


@router.get("/templates")
async def get_templates(company: CurrentCompany):
    """List WhatsApp message templates for current company (for campaign builder picker)."""
    templates = await list_templates(company.api_token, company.whatsapp_business_id)
    return {"templates": templates}
