"""Dashboard API - KPIs and recent campaigns (company-scoped)."""
from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import CurrentCompany
from app.core.database import get_db
from app.crud import campaign as campaign_crud
from app.crud import dashboard as dashboard_crud
from app.schemas.campaign import CampaignResponse
from app.models.campaign import Campaign
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


def _campaign_to_response(c: Campaign) -> CampaignResponse:
    return CampaignResponse(
        id=c.id,
        company_id=c.company_id,
        name=c.name,
        status=c.status.value,
        template_name=c.template_name,
        template_variables=c.template_variables,
        media_url=c.media_url,
        audience_segmentation=c.audience_segmentation,
        created_at=c.created_at,
        updated_at=c.updated_at,
    )


@router.get("/kpis")
async def get_kpis(
    session: Annotated[AsyncSession, Depends(get_db)],
    company: CurrentCompany,
):
    """KPIs: total campaigns sent, delivery rate %, total contacts. Company-scoped."""
    return await dashboard_crud.get_kpis(session, company.id)


@router.get("/recent-campaigns", response_model=list[CampaignResponse])
async def get_recent_campaigns(
    session: Annotated[AsyncSession, Depends(get_db)],
    company: CurrentCompany,
):
    """Last 5 campaigns with status (for dashboard). Company-scoped."""
    campaigns = await campaign_crud.get_campaigns(
        session, company.id, skip=0, limit=5
    )
    return [_campaign_to_response(c) for c in campaigns]
