"""Dashboard KPIs - company-scoped counts."""
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.campaign import Campaign, CampaignStatus
from app.models.campaign_log import CampaignLog
from app.models.customer import Customer
from app.models.campaign_log import LogStatus


async def get_kpis(
    session: AsyncSession,
    company_id: int,
) -> dict:
    """
    Return total_campaigns_sent (Completed), delivery_rate_pct (Sent+Delivered+Read / total logs),
    total_contacts (customer count). All company-scoped.
    """
    # Campaigns completed
    q_campaigns = select(func.count(Campaign.id)).where(
        Campaign.company_id == company_id,
        Campaign.status == CampaignStatus.COMPLETED,
    )
    r = await session.execute(q_campaigns)
    total_campaigns_sent = r.scalar() or 0

    # Total customers
    q_customers = select(func.count(Customer.id)).where(Customer.company_id == company_id)
    r = await session.execute(q_customers)
    total_contacts = r.scalar() or 0

    # Logs: total and delivered (SENT + DELIVERED + READ)
    # CampaignLog is via campaign -> company; join Campaign to filter by company_id
    q_total_logs = (
        select(func.count(CampaignLog.id))
        .join(Campaign, CampaignLog.campaign_id == Campaign.id)
        .where(Campaign.company_id == company_id)
    )
    r = await session.execute(q_total_logs)
    total_logs = r.scalar() or 0

    q_delivered_logs = (
        select(func.count(CampaignLog.id))
        .join(Campaign, CampaignLog.campaign_id == Campaign.id)
        .where(
            Campaign.company_id == company_id,
            CampaignLog.status.in_([LogStatus.SENT, LogStatus.DELIVERED, LogStatus.READ]),
        )
    )
    r = await session.execute(q_delivered_logs)
    delivered_logs = r.scalar() or 0

    delivery_rate_pct = (delivered_logs / total_logs * 100) if total_logs else 0.0

    return {
        "total_campaigns_sent": total_campaigns_sent,
        "delivery_rate_pct": round(delivery_rate_pct, 2),
        "total_contacts": total_contacts,
    }
