from pydantic import EmailStr, Field

from app.schemas.accounts import StrictSchema


class ReviewSubmitSchema(StrictSchema):
    rating: int = Field(ge=1, le=5)
    comment: str = Field(default="", max_length=2000)


class ReviewModerateSchema(StrictSchema):
    action: str = Field(pattern="^(approve|hide)$")


class ReviewReplySchema(StrictSchema):
    reply_text: str = Field(min_length=1, max_length=2000)


class ShopSettingsUpdateSchema(StrictSchema):
    """All 17 ShopSettings fields explicitly typed (A1)."""

    shop_name: str = Field(min_length=1, max_length=150)
    shop_address: str = Field(min_length=1, max_length=500)
    shop_phone: str = Field(min_length=8, max_length=15)
    shop_email: EmailStr
    payment_provider: str = Field(min_length=1, max_length=50)
    bank_transfer_enabled: bool
    cod_enabled: bool
    bank_name: str = Field(default="", max_length=100)
    bank_account_number: str = Field(default="", max_length=50)
    bank_account_holder: str = Field(default="", max_length=100)
    payment_time_limit_hours: int = Field(gt=0)
    shipping_provider: str = Field(min_length=1, max_length=50)
    shipping_fee: int = Field(ge=0)
    low_stock_threshold: int = Field(ge=0)
    review_moderation: str = Field(pattern="^(manual|automatic)$")
    privacy_policy: str = Field(min_length=1, max_length=10000)
    return_policy: str = Field(min_length=1, max_length=10000)


class NotificationSettingsUpdateSchema(StrictSchema):
    """Explicit email service fields (A2)."""

    provider: str = Field(min_length=1, max_length=50)
    credentials: str = Field(min_length=1, max_length=500)
    sender_name: str = Field(min_length=1, max_length=100)
    sender_email: EmailStr
