"""Campaign bulk send: resolve audience, build variables, throttle, log."""
from __future__ import annotations

import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models.campaign import Campaign, CampaignStatus
from app.models.campaign_log import CampaignLog
from app.models.customer import Customer
from app.models.company import Company
from app.services import whatsapp as whatsapp_service
from app.crud import customer as customer_crud


def resolve_body_variables(
    template_variables: dict | None,
    customer_name: str,
) -> list[str]:
    """
    Build ordered body variables for WhatsApp template.
    template_variables e.g. {"1": "customer_name", "2": "Hello"} -> ["Alice", "Hello"].
    """
    if not template_variables:
        return []
    ordered = sorted(
        (k, v) for k, v in template_variables.items()
        if isinstance(k, str) and k.isdigit()
    )
    result = []
    for _key, value in ordered:
        if value == "customer_name":
            result.append(customer_name)
        else:
            result.append(str(value))
    return result


async def run_campaign_send(campaign_id: int, company_id: int) -> None:
    """
    Background task: load campaign and company, resolve audience, send to each
    customer with throttle, write CampaignLog, set campaign to Completed.
    """
    from app.core.database import async_session_factory
    from app.crud import campaign as campaign_crud

    settings = get_settings()
    delay = settings.whatsapp_send_delay_seconds

    async with async_session_factory() as session:
        campaign = await campaign_crud.get_campaign_by_id(
            session, campaign_id, company_id
        )
        if not campaign:
            return
        company_result = await session.execute(
            select(Company).where(Company.id == company_id)
        )
        company = company_result.scalar_one_or_none()
        if not company:
            return

        customers = await customer_crud.get_customers(
            session,
            company_id,
            segmentation=campaign.audience_segmentation,
            limit=100_000,
        )

        for customer in customers:
            body_vars = resolve_body_variables(
                campaign.template_variables,
                customer.name,
            )
            success, message_id_or_error = await whatsapp_service.send_template_message(
                api_token=company.api_token,
                phone_number_id=company.phone_number_id,
                to_phone=customer.phone_number,
                template_name=campaign.template_name,
                body_variables=body_vars if body_vars else None,
                media_url=campaign.media_url,
            )
            from app.models.campaign_log import LogStatus

            status = LogStatus.SENT if success else LogStatus.FAILED
            error_msg = None if success else message_id_or_error
            msg_id = message_id_or_error if success else None
            log = CampaignLog(
                campaign_id=campaign.id,
                customer_id=customer.id,
                message_id=msg_id,
                status=status,
                error_message=error_msg,
            )
            session.add(log)
            await session.flush()
            await asyncio.sleep(delay)

        await campaign_crud.set_campaign_status(
            session, campaign_id, company_id, CampaignStatus.COMPLETED
        )
        await session.commit()