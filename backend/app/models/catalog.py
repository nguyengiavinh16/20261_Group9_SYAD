from datetime import datetime

from sqlalchemy import JSON, Boolean, CheckConstraint, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.accounts import utcnow


class Category(Base):
    __tablename__ = "categories"

    category_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    products: Mapped[list["Product"]] = relationship(back_populates="category")


class Product(Base):
    __tablename__ = "products"
    __table_args__ = (
        CheckConstraint("price >= 0", name="ck_products_price"),
        CheckConstraint("lead_time_days >= 0", name="ck_products_lead_time"),
        CheckConstraint("stock >= 0", name="ck_products_stock"),
        CheckConstraint("reserved_quantity >= 0", name="ck_products_reserved"),
    )

    product_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.category_id"), nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    price: Mapped[int] = mapped_column(Integer, nullable=False)
    images: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    lead_time_days: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    stock: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    reserved_quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_published: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow)

    category: Mapped["Category"] = relationship(back_populates="products")
    customization_options: Mapped[list["CustomizationOption"]] = relationship(
        back_populates="product", cascade="all, delete-orphan", order_by="CustomizationOption.option_id"
    )
    stock_records: Mapped[list["StockRecord"]] = relationship(
        back_populates="product", cascade="all, delete-orphan", order_by="StockRecord.created_at.desc()"
    )

    @property
    def available_stock(self) -> int:
        return max(0, self.stock - self.reserved_quantity)

    @property
    def is_in_stock(self) -> bool:
        return self.available_stock > 0


class CustomizationOption(Base):
    __tablename__ = "customization_options"
    __table_args__ = (
        CheckConstraint("type IN ('choice', 'text')", name="ck_custom_option_type"),
        CheckConstraint("max_length IS NULL OR max_length > 0", name="ck_custom_option_max_len"),
        CheckConstraint("surcharge >= 0", name="ck_custom_option_surcharge"),
    )

    option_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.product_id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    type: Mapped[str] = mapped_column(String(20), nullable=False)
    allowed_values: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    max_length: Mapped[int | None] = mapped_column(Integer, nullable=True)
    surcharge: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_required: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    product: Mapped["Product"] = relationship(back_populates="customization_options")

    def validate_value(self, value: str | None) -> tuple[bool, str | None]:
        cleaned = (value or "").strip()
        if not cleaned:
            if self.is_required:
                return False, f"Option '{self.name}' is required."
            return True, None
        if self.type == "choice":
            allowed = self.allowed_values or []
            if cleaned not in allowed:
                return False, f"Invalid choice for '{self.name}'."
        elif self.type == "text":
            if self.max_length and len(cleaned) > self.max_length:
                return False, f"'{self.name}' exceeds maximum length of {self.max_length} characters."
        return True, None


class StockRecord(Base):
    __tablename__ = "stock_records"
    __table_args__ = (CheckConstraint("stock_after >= 0", name="ck_stock_records_after"),)

    record_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.product_id", ondelete="CASCADE"), nullable=False)
    change: Mapped[int] = mapped_column(Integer, nullable=False)
    stock_after: Mapped[int] = mapped_column(Integer, nullable=False)
    reason: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow)

    product: Mapped["Product"] = relationship(back_populates="stock_records")
