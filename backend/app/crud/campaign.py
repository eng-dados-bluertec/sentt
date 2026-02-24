"""Campaign CRUD - all queries scoped by company_id."""
from datetime import datetime, timezone

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.campaign import Campaign, CampaignStatus


async def get_campaigns(
    session: AsyncSession,
    company_id: int,
    *,
    status: CampaignStatus | None = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Campaign]:
    """List campaigns for company; optional status filter; order by created_at desc."""
    q = select(Campaign).where(Campaign.company_id == company_id)
    if status is not None:
        q = q.where(Campaign.status == status)
    q = q.order_by(Campaign.created_at.desc()).offset(skip).limit(limit)
    result = await session.execute(q)
    return list(result.scalars().all())


async def get_campaign_by_id(
    session: AsyncSession,
    campaign_id: int,
    company_id: int,
) -> Campaign | None:
    """Get one campaign by id; must belong to company."""
    q = select(Campaign).where(Campaign.id == campaign_id, Campaign.company_id == company_id)
    result = await session.execute(q)
    return result.scalar_one_or_none()


async def create_campaign(
    session: AsyncSession,
    company_id: int,
    *,
    name: str,
    template_name: str,
    template_variables: dict | None = None,
    media_url: str | None = None,
    audience_segmentation: str | None = None,
) -> Campaign:
    """Create campaign as Draft. audience_segmentation null = all contacts."""
    campaign = Campaign(
        company_id=company_id,
        name=name,
        status=CampaignStatus.DRAFT,
        template_name=template_name,
        template_variables=template_variables,
        media_url=media_url,
        audience_segmentation=audience_segmentation,
    )
    session.add(campaign)
    await session.flush()
    return campaign


async def update_campaign(
    session: AsyncSession,
    campaign_id: int,
    company_id: int,
    *,
    name: str | None = None,
    template_name: str | None = None,
    template_variables: dict | None = None,
    media_url: str | None = None,
    audience_segmentation: str | None = None,
) -> Campaign | None:
    """Update campaign (Draft only); must belong to company."""
    campaign = await get_campaign_by_id(session, campaign_id, company_id)
    if not campaign or campaign.status != CampaignStatus.DRAFT:
        return None
    if name is not None:
        campaign.name = name
    if template_name is not None:
        campaign.template_name = template_name
    if template_variables is not None:
        campaign.template_variables = template_variables
    if media_url is not None:
        campaign.media_url = media_url
    if audience_segmentation is not None:
        campaign.audience_segmentation = audience_segmentation
    campaign.updated_at = datetime.now(timezone.utc)
    await session.flush()
    return campaign


async def set_campaign_status(
    session: AsyncSession,
    campaign_id: int,
    company_id: int,
    status: CampaignStatus,
) -> Campaign | None:
    """Set campaign status; must belong to company."""
    campaign = await get_campaign_by_id(session, campaign_id, company_id)
    if not campaign:
        return None
    campaign.status = status
    campaign.updated_at = datetime.now(timezone.utc)
    await session.flush()
    return campaign
