"""Development-only test email provider."""

import httpx

from ..config import get_settings


class TestEmailSendError(Exception):
    """Raised when a test email cannot be sent."""


class TestEmailProvider:
    def send(self, recipient: str, subject: str, body: str) -> str:
        settings = get_settings()
        if settings.app_env != "development":
            raise TestEmailSendError("Test email sending is only available in development")
        if settings.email_test_provider != "resend":
            raise TestEmailSendError("Email test provider is not configured")
        if not settings.resend_api_key or not settings.email_test_from_address:
            raise TestEmailSendError("Email test provider credentials are incomplete")

        try:
            with httpx.Client(timeout=15.0) as client:
                response = client.post(
                    "https://api.resend.com/emails",
                    headers={
                        "Authorization": f"Bearer {settings.resend_api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "from": settings.email_test_from_address,
                        "to": [recipient],
                        "subject": f"[TEST] {subject}",
                        "text": body,
                    },
                )
                response.raise_for_status()
        except (httpx.TimeoutException, httpx.HTTPStatusError, httpx.RequestError) as exc:
            raise TestEmailSendError("Email test provider request failed") from exc
        payload = response.json()
        return str(payload.get("id") or "sent")
