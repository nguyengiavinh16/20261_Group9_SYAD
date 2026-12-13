from datetime import datetime
import logging

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import decrypt_secret, encrypt_secret
from app.integrations.notification import get_notification_provider
from app.models.accounts import utcnow
from app.models.settings import NotificationLog, NotificationSettings, ShopSettings
from app.schemas.settings import NotificationSettingsUpdateSchema, ShopSettingsUpdateSchema

logger = logging.getLogger("handmade_shop.notifications")


def get_shop_settings(db: Session) -> ShopSettings:
    row = db.get(ShopSettings, 1)
    if not row:
        raise HTTPException(status_code=500, detail="Shop settings are not initialized.")
    return row


def update_shop_settings(db: Session, payload: ShopSettingsUpdateSchema) -> ShopSettings:
    errors: list[str] = []
    if not payload.bank_transfer_enabled and not payload.cod_enabled:
        errors.append("At least one payment method (Bank Transfer or COD) must be enabled.")
    if payload.bank_transfer_enabled:
        if not payload.bank_name.strip() or not payload.bank_account_number.strip() or not payload.bank_account_holder.strip():
            errors.append("Bank name, account number, and account holder are required when Bank Transfer is enabled.")
    if errors:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=errors)

    row = get_shop_settings(db)
    row.shop_name = payload.shop_name
    row.shop_address = payload.shop_address
    row.shop_phone = payload.shop_phone
    row.shop_email = str(payload.shop_email)
    row.payment_provider = payload.payment_provider
    row.bank_transfer_enabled = payload.bank_transfer_enabled
    row.cod_enabled = payload.cod_enabled
    row.bank_name = payload.bank_name.strip() or None
    row.bank_account_number = payload.bank_account_number.strip() or None
    row.bank_account_holder = payload.bank_account_holder.strip() or None
    row.payment_time_limit_hours = payload.payment_time_limit_hours
    row.shipping_provider = payload.shipping_provider
    row.shipping_fee = payload.shipping_fee
    row.low_stock_threshold = payload.low_stock_threshold
    row.review_moderation = payload.review_moderation
    row.privacy_policy = payload.privacy_policy
    row.return_policy = payload.return_policy
    db.commit()
    db.refresh(row)
    return row


def get_notification_settings(db: Session) -> NotificationSettings:
    row = db.get(NotificationSettings, 1)
    if not row:
        raise HTTPException(status_code=500, detail="Notification settings are not initialized.")
    return row


def save_and_test_notification_settings(
    db: Session, payload: NotificationSettingsUpdateSchema, admin_email: str
) -> NotificationSettings:
    provider = get_notification_provider(payload.provider, payload.credentials)
    try:
        provider.send_email(
            recipient_email=admin_email,
            subject="Handmade Shop - Test Notification Configuration",
            body="Your email notification service configuration is working properly.",
            sender_name=payload.sender_name,
            sender_email=str(payload.sender_email),
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Test email rejected or provider unreachable: {exc}",
        ) from exc

    row = get_notification_settings(db)
    row.provider = payload.provider
    row.credentials = encrypt_secret(payload.credentials)
    row.sender_name = payload.sender_name
    row.sender_email = str(payload.sender_email)
    row.updated_at = utcnow()
    db.commit()
    db.refresh(row)
    return row


def _build_email_content(event_type: str, context: dict) -> tuple[str, str]:
    order_code = context.get("order_code", "")
    templates = {
        "order_placed": (
            f"Order {order_code} Received",
            f"Thank you for your order {order_code}. Total: {context.get('total', 0):,} VND. Status: Pending Confirmation.",
        ),
        "order_confirmed": (
            f"Order {order_code} Confirmed",
            f"Your order {order_code} has been confirmed by the shop owner.",
        ),
        "order_rejected": (
            f"Order {order_code} Rejected",
            f"Your order {order_code} was rejected. Reason: {context.get('reason', 'N/A')}",
        ),
        "order_cancelled": (
            f"Order {order_code} Cancelled",
            f"Your order {order_code} has been cancelled due to overdue unpaid bank transfer.",
        ),
        "order_in_preparation": (
            f"Order {order_code} In Preparation",
            f"We have started crafting your order {order_code}. Estimated production lead time: {context.get('lead_time_days', 1)} day(s).",
        ),
        "order_shipped": (
            f"Order {order_code} Shipped",
            f"Your order {order_code} has been shipped via {context.get('carrier', '')}. Tracking code: {context.get('tracking_code', '')}.",
        ),
        "order_completed": (
            f"Order {order_code} Completed",
            f"Your order {order_code} is completed. Thank you for shopping with us!",
        ),
        "password_reset": (
            "Password Reset Request",
            f"Use this link to reset your password (valid for {settings.TOKEN_EXPIRY_MINUTES} minutes): {context.get('reset_url', '')}",
        ),
    }
    return templates.get(event_type, (f"Notification: {event_type}", str(context)))


def send_notification(db: Session, recipient_email: str, event_type: str, context: dict) -> NotificationLog:
    subject, body = _build_email_content(event_type, context)
    log_entry = NotificationLog(
        recipient_email=recipient_email,
        event_type=event_type,
        subject=subject,
        status="Retrying",
        retry_count=0,
    )
    try:
        ns = get_notification_settings(db)
        creds = decrypt_secret(ns.credentials)
        provider = get_notification_provider(ns.provider, creds)
        provider.send_email(
            recipient_email=recipient_email,
            subject=subject,
            body=body,
            sender_name=ns.sender_name,
            sender_email=ns.sender_email,
        )
        log_entry.status = "Sent"
        log_entry.last_error = None
    except Exception as exc:
        logger.warning("Notification delivery failed for %s (%s): %s", recipient_email, event_type, exc)
        log_entry.retry_count = 1
        log_entry.last_error = str(exc)
        log_entry.status = "Failed" if log_entry.retry_count >= settings.MAX_RETRY_ATTEMPTS else "Retrying"

    db.add(log_entry)
    db.commit()
    db.refresh(log_entry)
    return log_entry


def retry_failed_notifications(db: Session) -> list[NotificationLog]:
    pending = db.scalars(
        select(NotificationLog).where(NotificationLog.status == "Retrying").order_by(NotificationLog.created_at.asc())
    ).all()
    if not pending:
        return []
    ns = get_notification_settings(db)
    creds = decrypt_secret(ns.credentials)
    provider = get_notification_provider(ns.provider, creds)
    for entry in pending:
        try:
            provider.send_email(
                recipient_email=entry.recipient_email,
                subject=entry.subject,
                body=f"[Retry #{entry.retry_count + 1}] {entry.subject}",
                sender_name=ns.sender_name,
                sender_email=ns.sender_email,
            )
            entry.status = "Sent"
            entry.last_error = None
        except Exception as exc:
            entry.retry_count += 1
            entry.last_error = str(exc)
            if entry.retry_count >= settings.MAX_RETRY_ATTEMPTS:
                entry.status = "Failed"
    db.commit()
    return list(pending)
