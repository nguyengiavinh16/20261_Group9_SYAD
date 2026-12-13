from pydantic import Field, field_validator

from app.schemas.accounts import StrictSchema


class ProductCreateSchema(StrictSchema):
    name: str = Field(min_length=1, max_length=150)
    description: str = Field(default="", max_length=5000)
    images: list[str] = Field(default_factory=list)
    price: int = Field(ge=0)
    category_id: int = Field(gt=0)
    lead_time_days: int = Field(ge=0)
    initial_stock: int = Field(ge=0)
    is_published: bool = True


class ProductMetadataUpdateSchema(StrictSchema):
    """Explicitly excludes stock, reserved_quantity, and is_published."""

    name: str = Field(min_length=1, max_length=150)
    description: str = Field(default="", max_length=5000)
    images: list[str] = Field(default_factory=list)
    price: int = Field(ge=0)
    category_id: int = Field(gt=0)
    lead_time_days: int = Field(ge=0)


class ProductVisibilitySchema(StrictSchema):
    is_published: bool


class CustomizationOptionSaveSchema(StrictSchema):
    option_id: int | None = None
    name: str = Field(min_length=1, max_length=100)
    type: str = Field(pattern="^(choice|text)$")
    allowed_values: list[str] | None = None
    max_length: int | None = Field(default=None, gt=0)
    surcharge: int = Field(default=0, ge=0)
    is_required: bool = False

    @field_validator("allowed_values")
    @classmethod
    def clean_allowed_values(cls, v: list[str] | None) -> list[str] | None:
        if v is None:
            return None
        return [item.strip() for item in v if item and item.strip()]


class StockAdjustSchema(StrictSchema):
    new_stock: int = Field(ge=0)
    reason: str = Field(default="Manual adjustment", max_length=100)
