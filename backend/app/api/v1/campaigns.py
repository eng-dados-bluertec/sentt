"""Campaigns API - CRUD, list, estimated recipients, logs, launch, send-test; all company-scoped from JWT."""
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status

from app.api.deps import CurrentCompany, CurrentUser
from app.core.database import get_db
from app.crud import campaign as campaign_crud
from app.crud import campaign_log as log_crud
from app.crud import customer as customer_crud
from app.models.campaign import Campaign, CampaignStatus
from app.models.user import User
from app.schemas.campaign import (
    CampaignCreate,
    CampaignResponse,
    CampaignUpdate,
    EstimatedRecipientsResponse,
)
from app.schemas.campaign_log import CampaignLogResponse
from app.services.campaign_send import run_campaign_send
from app.services import whatsapp as whatsapp_service
from app.services.campaign_send import resolve_body_variables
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


@router.get("", response_model=list[CampaignResponse])
async def list_campaigns(
    session: Annotated[AsyncSession, Depends(get_db)],
    company: CurrentCompany,
    status_filter: str | None = Query(None, alias="status"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
):
    """List campaigns for current company; optional status filter; order by recent."""
    status_enum = None
    if status_filter:
        try:
            status_enum = CampaignStatus(status_filter)
        except ValueError:
            pass
    campaigns = await campaign_crud.get_campaigns(
        session, company.id, status=status_enum, skip=skip, limit=limit
    )
    return [_campaign_to_response(c) for c in campaigns]


@router.get("/estimated-recipients", response_model=EstimatedRecipientsResponse)
async def estimated_recipients(
    session: Annotated[AsyncSession, Depends(get_db)],
    company: CurrentCompany,
    segmentation: str | None = Query(None, description="Segmentation filter; empty = all"),
):
    """Count customers matching audience (for campaign builder). Company-scoped."""
    count = await customer_crud.count_customers(session, company.id, segmentation=segmentation)
    return EstimatedRecipientsResponse(count=count)


@router.post("", response_model=CampaignResponse, status_code=status.HTTP_201_CREATED)
async def create_campaign(
    session: Annotated[AsyncSession, Depends(get_db)],
    company: CurrentCompany,
    body: CampaignCreate,
):
    """Create campaign as Draft. Audience: null = all, else list of tags."""
    campaign = await campaign_crud.create_campaign(
        session,
        company.id,
        name=body.name,
        template_name=body.template_name,
        template_variables=body.template_variables,
        media_url=body.media_url,
        audience_segmentation=body.audience_segmentation,
    )
    await session.commit()
    return _campaign_to_response(campaign)


@router.get("/{campaign_id}", response_model=CampaignResponse)
async def get_campaign(
    session: Annotated[AsyncSession, Depends(get_db)],
    company: CurrentCompany,
    campaign_id: int,
):
    """Get campaign by id; must belong to current company."""
    campaign = await campaign_crud.get_campaign_by_id(session, campaign_id, company.id)
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found")
    return _campaign_to_response(campaign)


@router.patch("/{campaign_id}", response_model=CampaignResponse)
async def update_campaign(
    session: Annotated[AsyncSession, Depends(get_db)],
    company: CurrentCompany,
    campaign_id: int,
    body: CampaignUpdate,
):
    """Update campaign (Draft only); must belong to current company."""
    campaign = await campaign_crud.update_campaign(
        session,
        campaign_id,
        company.id,
        name=body.name,
        template_name=body.template_name,
        template_variables=body.template_variables,
        media_url=body.media_url,
        audience_segmentation=body.audience_segmentation,
    )
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found or not in Draft status",
        )
    await session.commit()
    return _campaign_to_response(campaign)


@router.get("/{campaign_id}/logs", response_model=list[CampaignLogResponse])
async def get_campaign_logs(
    session: Annotated[AsyncSession, Depends(get_db)],
    company: CurrentCompany,
    campaign_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):
    """List logs for campaign (paginated); campaign must belong to current company."""
    logs = await log_crud.get_logs_by_campaign_id(
        session, campaign_id, company.id, skip=skip, limit=limit
    )
    return [
        CampaignLogResponse(
            id=log.id,
            campaign_id=log.campaign_id,
            customer_id=log.customer_id,
            message_id=log.message_id,
            status=log.status.value,
            error_message=log.error_message,
        )
        for log in logs
    ]


@router.post("/{campaign_id}/launch", status_code=status.HTTP_202_ACCEPTED)
async def launch_campaign(
    session: Annotated[AsyncSession, Depends(get_db)],
    company: CurrentCompany,
    campaign_id: int,
    background_tasks: BackgroundTasks,
):
    """Launch campaign: set Processing, enqueue bulk send in background, return 202."""
    campaign = await campaign_crud.get_campaign_by_id(session, campaign_id, company.id)
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found")
    if campaign.status != CampaignStatus.DRAFT and campaign.status != CampaignStatus.SCHEDULED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Campaign can only be launched when in Draft or Scheduled status",
        )
    await campaign_crud.set_campaign_status(
        session, campaign_id, company.id, CampaignStatus.PROCESSING
    )
    await session.commit()
    background_tasks.add_task(run_campaign_send, campaign_id, company.id)
    return {"message": "Campaign launched"}


@router.post("/{campaign_id}/send-test", status_code=status.HTTP_200_OK)
async def send_test_message(
    session: Annotated[AsyncSession, Depends(get_db)],
    company: CurrentCompany,
    current_user: CurrentUser,
    campaign_id: int,
):
    """Send one test message to the current user's phone (same template + variables)."""
    campaign = await campaign_crud.get_campaign_by_id(session, campaign_id, company.id)
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found")
    if not current_user.phone_number:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No phone number set for your user. Set phone_number to receive test messages.",
        )
    # Use "Test" as customer name for preview
    body_vars = resolve_body_variables(campaign.template_variables, "Test")
    success, msg_id_or_error = await whatsapp_service.send_template_message(
        api_token=company.api_token,
        phone_number_id=company.phone_number_id,
        to_phone=current_user.phone_number,
        template_name=campaign.template_name,
        body_variables=body_vars if body_vars else None,
        media_url=campaign.media_url,
    )
    if not success:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=msg_id_or_error or "Failed to send test message",
        )
    return {"message": "Test message sent", "message_id": msg_id_or_error}
