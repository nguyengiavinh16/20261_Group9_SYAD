from pydantic import EmailStr, Field

from app.schemas.accounts import StrictSchema


class SelectedOptionInput(StrictSchema):
    option_id: int = Field(gt=0)
    value: str = Field(default="", max_length=255)


class ValidateCustomizationSchema(StrictSchema):
    product_id: int = Field(gt=0)
    selected_options: list[SelectedOptionInput] = Field(default_factory=list)


class AddCartItemSchema(StrictSchema):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)
    selected_options: list[SelectedOptionInput] = Field(default_factory=list)


class UpdateCartItemQtySchema(StrictSchema):
    quantity: int = Field(gt=0)


class PlaceOrderSchema(StrictSchema):
    """Explicitly typed shipping & payment fields (no bundled dict, no total/status)."""

    recipient_name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=9, max_length=15)
    email: EmailStr
    shipping_address: str = Field(min_length=5, max_length=500)
    payment_method: str = Field(pattern="^(bank_transfer|cod)$")


class RejectOrderSchema(StrictSchema):
    reason: str = Field(min_length=2, max_length=500)


class ShipOrderSchema(StrictSchema):
    carrier: str = Field(min_length=1, max_length=100)
    tracking_code: str = Field(min_length=1, max_length=100)
