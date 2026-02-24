"""CampaignLog CRUD - access via campaign (company-scoped)."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.campaign import Campaign
from app.models.campaign_log import CampaignLog


async def get_logs_by_campaign_id(
    session: AsyncSession,
    campaign_id: int,
    company_id: int,
    *,
    skip: int = 0,
    limit: int = 50,
) -> list[CampaignLog]:
    """List logs for a campaign; campaign must belong to company."""
    # Ensure campaign belongs to company
    q_campaign = select(Campaign).where(Campaign.id == campaign_id, Campaign.company_id == company_id)
    r = await session.execute(q_campaign)
    if not r.scalar_one_or_none():
        return []
    q = (
        select(CampaignLog)
        .where(CampaignLog.campaign_id == campaign_id)
        .order_by(CampaignLog.id.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await session.execute(q)
    return list(result.scalars().all())
