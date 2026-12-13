from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.accounts import utcnow


class ShopSettings(Base):
    __tablename__ = "shop_settings"
    __table_args__ = (
        CheckConstraint("setting_id = 1", name="ck_shop_settings_singleton"),
        CheckConstraint("payment_time_limit_hours > 0", name="ck_shop_settings_pay_hours"),
        CheckConstraint("shipping_fee >= 0", name="ck_shop_settings_shipping_fee"),
        CheckConstraint("low_stock_threshold >= 0", name="ck_shop_settings_low_stock"),
        CheckConstraint("review_moderation IN ('manual', 'automatic')", name="ck_shop_settings_moderation"),
    )

    setting_id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    shop_name: Mapped[str] = mapped_column(String(150), nullable=False)
    shop_address: Mapped[str] = mapped_column(Text, nullable=False)
    shop_phone: Mapped[str] = mapped_column(String(15), nullable=False)
    shop_email: Mapped[str] = mapped_column(String(150), nullable=False)
    payment_provider: Mapped[str] = mapped_column(String(50), nullable=False, default="manual")
    bank_transfer_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    cod_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    bank_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    bank_account_number: Mapped[str | None] = mapped_column(String(50), nullable=True)
    bank_account_holder: Mapped[str | None] = mapped_column(String(100), nullable=True)
    payment_time_limit_hours: Mapped[int] = mapped_column(Integer, nullable=False, default=24)
    shipping_provider: Mapped[str] = mapped_column(String(50), nullable=False, default="manual")
    shipping_fee: Mapped[int] = mapped_column(Integer, nullable=False, default=30000)
    low_stock_threshold: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    review_moderation: Mapped[str] = mapped_column(String(20), nullable=False, default="manual")
    privacy_policy: Mapped[str] = mapped_column(Text, nullable=False)
    return_policy: Mapped[str] = mapped_column(Text, nullable=False)

    def get_enabled_payment_methods(self) -> list[str]:
        methods: list[str] = []
        if self.bank_transfer_enabled:
            methods.append("bank_transfer")
        if self.cod_enabled:
            methods.append("cod")
        return methods


class NotificationSettings(Base):
    __tablename__ = "notification_settings"
    __table_args__ = (CheckConstraint("setting_id = 1", name="ck_notification_settings_singleton"),)

    setting_id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    provider: Mapped[str] = mapped_column(String(50), nullable=False)
    credentials: Mapped[str] = mapped_column(Text, nullable=False)
    sender_name: Mapped[str] = mapped_column(String(100), nullable=False)
    sender_email: Mapped[str] = mapped_column(String(150), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)


class NotificationLog(Base):
    __tablename__ = "notification_logs"
    __table_args__ = (
        CheckConstraint("status IN ('Sent', 'Retrying', 'Failed')", name="ck_notification_logs_status"),
        CheckConstraint("retry_count >= 0", name="ck_notification_logs_retry"),
    )

    log_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    recipient_email: Mapped[str] = mapped_column(String(150), nullable=False)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)
    subject: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    retry_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow)
