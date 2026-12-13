from pydantic import BaseModel, ConfigDict, EmailStr, Field


class StrictSchema(BaseModel):
    """Base input schema rejecting any extra/undeclared fields (anti-mass-assignment)."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class RegisterRequest(StrictSchema):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class LoginRequest(StrictSchema):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)
    portal_type: str = Field(pattern="^(storefront|admin)$")


class PasswordResetRequestSchema(StrictSchema):
    email: EmailStr


class PasswordResetConfirmSchema(StrictSchema):
    token: str = Field(min_length=8, max_length=255)
    new_password: str = Field(min_length=6, max_length=128)
    confirm_password: str = Field(min_length=6, max_length=128)


class OwnerProfileUpdateSchema(StrictSchema):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    phone: str = Field(min_length=9, max_length=15)


class OwnerPasswordChangeSchema(StrictSchema):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=6, max_length=128)
    confirm_new_password: str = Field(min_length=6, max_length=128)


class CustomerShippingUpdateSchema(StrictSchema):
    address_line: str = Field(min_length=2, max_length=255)
    ward: str = Field(min_length=1, max_length=100)
    province: str = Field(min_length=1, max_length=100)
