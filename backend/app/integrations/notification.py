from abc import ABC, abstractmethod
from email.message import EmailMessage
import logging
import smtplib

import httpx

logger = logging.getLogger("handmade_shop.notifications")


class NotificationProvider(ABC):
    """Abstract email delivery integration layer (A2, N1)."""

    @abstractmethod
    def send_email(
        self,
        recipient_email: str,
        subject: str,
        body: str,
        sender_name: str,
        sender_email: str,
    ) -> None:
        """Deliver an email or raise an exception on failure."""


class ConsoleNotificationProvider(NotificationProvider):
    """Prototype/dev email provider that logs outgoing emails locally."""

    def __init__(self, credentials: str) -> None:
        self._credentials = credentials

    def send_email(
        self,
        recipient_email: str,
        subject: str,
        body: str,
        sender_name: str,
        sender_email: str,
    ) -> None:
        if not self._credentials or self._credentials.strip().upper() == "INVALID":
            raise RuntimeError("Notification provider rejected credentials.")
        logger.info(
            "EMAIL SENT | From: %s <%s> | To: %s | Subject: %s\n%s",
            sender_name,
            sender_email,
            recipient_email,
            subject,
            body,
        )


class SmtpNotificationProvider(NotificationProvider):
    """Standard SMTP email sender (e.g., Gmail SMTP)."""

    def __init__(self, credentials: str, host: str = "smtp.gmail.com", port: int = 465) -> None:
        self._password = credentials
        self._host = host
        self._port = port

    def send_email(
        self,
        recipient_email: str,
        subject: str,
        body: str,
        sender_name: str,
        sender_email: str,
    ) -> None:
        if not self._password:
            raise RuntimeError("Missing SMTP credentials.")
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = f"{sender_name} <{sender_email}>"
        msg["To"] = recipient_email
        msg.set_content(body)
        with smtplib.SMTP_SSL(self._host, self._port, timeout=10) as server:
            server.login(sender_email, self._password)
            server.send_message(msg)


class SendGridNotificationProvider(NotificationProvider):
    """SendGrid REST API email provider."""

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    def send_email(
        self,
        recipient_email: str,
        subject: str,
        body: str,
        sender_name: str,
        sender_email: str,
    ) -> None:
        if not self._api_key:
            raise RuntimeError("Missing SendGrid API key.")
        resp = httpx.post(
            "https://api.sendgrid.com/v3/mail/send",
            headers={"Authorization": f"Bearer {self._api_key}", "Content-Type": "application/json"},
            json={
                "personalizations": [{"to": [{"email": recipient_email}]}],
                "from": {"email": sender_email, "name": sender_name},
                "subject": subject,
                "content": [{"type": "text/plain", "value": body}],
            },
            timeout=10.0,
        )
        if resp.status_code >= 400:
            raise RuntimeError(f"SendGrid error {resp.status_code}: {resp.text}")


def get_notification_provider(provider_name: str, credentials: str) -> NotificationProvider:
    normalized = (provider_name or "console").strip().lower()
    if normalized in {"gmail_smtp", "smtp"}:
        return SmtpNotificationProvider(credentials=credentials)
    if normalized == "sendgrid":
        return SendGridNotificationProvider(api_key=credentials)
    return ConsoleNotificationProvider(credentials=credentials)
