"""WhatsApp Cloud API client; when mock_whatsapp=True returns fake data (no Meta credentials)."""
from __future__ import annotations

from app.core.config import get_settings

# ---------------------------------------------------------------------------
# Mock data for local/demo (no network, no credentials)
# ---------------------------------------------------------------------------

MOCK_TEMPLATES = [
    {
        "name": "hello_world",
        "language": "en",
        "status": "APPROVED",
        "components": [
            {"type": "BODY", "text": "Hello World!"},
        ],
    },
    {
        "name": "campaign_offer",
        "language": "en",
        "status": "APPROVED",
        "components": [
            {"type": "BODY", "text": "Hi {{1}}, we have a special offer for you: {{2}}. Reply YES to claim."},
        ],
    },
    {
        "name": "welcome_customer",
        "language": "en",
        "status": "APPROVED",
        "components": [
            {"type": "HEADER", "format": "TEXT", "text": "Welcome!"},
            {"type": "BODY", "text": "Hi {{1}}, thanks for joining. Your account is ready."},
        ],
    },
]


async def list_templates(api_token: str | None, _business_id: str | None = None) -> list[dict]:
    """List WhatsApp message templates. If mock_whatsapp=True, returns fake list."""
    if get_settings().mock_whatsapp:
        return MOCK_TEMPLATES
    # Real API: GET {base}/ {business_id}/message_templates
    import httpx
    base = get_settings().whatsapp_api_base_url
    url = f"{base}/me/message_templates"  # simplified; real path may include business id
    async with httpx.AsyncClient() as client:
        r = await client.get(url, headers={"Authorization": f"Bearer {api_token}"}, timeout=10.0)
        r.raise_for_status()
        data = r.json()
        return data.get("data", [])


async def send_template_message(
    *,
    api_token: str | None,
    phone_number_id: str | None,
    to_phone: str,
    template_name: str,
    language_code: str = "en",
    body_variables: list[str] | None = None,
    header_content: str | None = None,
    media_url: str | None = None,
) -> tuple[bool, str | None]:
    """
    Send a template message. Returns (success, message_id or error_message).
    If mock_whatsapp=True, simulates success and returns a fake message_id.
    """
    if get_settings().mock_whatsapp:
        # Simulate success; no network call
        fake_id = f"wamid.mock_{to_phone}_{template_name}"
        return True, fake_id
    # Real API: POST to WhatsApp Cloud API
    import httpx
    base = get_settings().whatsapp_api_base_url
    url = f"{base}/{phone_number_id}/messages"
    payload = {
        "messaging_product": "whatsapp",
        "to": to_phone.lstrip("+"),
        "type": "template",
        "template": {
            "name": template_name,
            "language": {"code": language_code},
        },
    }
    if body_variables:
        payload["template"]["components"] = [
            {"type": "body", "parameters": [{"type": "text", "text": v} for v in body_variables]}
        ]
    async with httpx.AsyncClient() as client:
        r = await client.post(
            url,
            headers={"Authorization": f"Bearer {api_token}", "Content-Type": "application/json"},
            json=payload,
            timeout=15.0,
        )
        if r.status_code != 200:
            return False, r.text or str(r.status_code)
        data = r.json()
        msg_id = (data.get("messages") or [{}])[0].get("id")
        return True, msg_id
