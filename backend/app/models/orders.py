from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.accounts import utcnow

ALLOWED_ORDER_TRANSITIONS: dict[str, set[str]] = {
    "Pending Confirmation": {"Confirmed", "Rejected", "Cancelled"},
    "Confirmed": {"In Preparation", "Cancelled"},
    "In Preparation": {"Shipped", "Cancelled"},
    "Shipped": {"Completed"},
    "Completed": set(),
    "Rejected": set(),
    "Cancelled": set(),
}


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint("items_total >= 0", name="ck_orders_items_total"),
        CheckConstraint("shipping_fee >= 0", name="ck_orders_shipping_fee"),
        CheckConstraint("total >= 0", name="ck_orders_total"),
    )

    order_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    order_code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    customer_id: Mapped[int | None] = mapped_column(
        ForeignKey("customers.user_id", ondelete="SET NULL"), nullable=True
    )
    recipient_name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str] = mapped_column(String(15), nullable=False)
    email: Mapped[str] = mapped_column(String(150), nullable=False)
    shipping_address: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="Pending Confirmation")
    items_total: Mapped[int] = mapped_column(Integer, nullable=False)
    shipping_fee: Mapped[int] = mapped_column(Integer, nullable=False)
    total: Mapped[int] = mapped_column(Integer, nullable=False)
    payment_deadline: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order", cascade="all, delete-orphan", order_by="OrderItem.order_item_id"
    )
    payment: Mapped["Payment | None"] = relationship(
        back_populates="order", uselist=False, cascade="all, delete-orphan"
    )
    shipment: Mapped["Shipment | None"] = relationship(
        back_populates="order", uselist=False, cascade="all, delete-orphan"
    )

    def can_change_to(self, target_status: str) -> bool:
        return target_status in ALLOWED_ORDER_TRANSITIONS.get(self.status, set())


class OrderItem(Base):
    __tablename__ = "order_items"
    __table_args__ = (
        CheckConstraint("unit_price >= 0", name="ck_order_items_unit_price"),
        CheckConstraint("quantity > 0", name="ck_order_items_quantity"),
    )

    order_item_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.order_id", ondelete="CASCADE"), nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.product_id"), nullable=False)
    product_name: Mapped[str] = mapped_column(String(150), nullable=False)
    unit_price: Mapped[int] = mapped_column(Integer, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)

    order: Mapped["Order"] = relationship(back_populates="items")
    product: Mapped["Product"] = relationship("Product")
    selected_options: Mapped[list["SelectedOption"]] = relationship(
        "SelectedOption",
        back_populates="order_item",
        cascade="all, delete-orphan",
        order_by="SelectedOption.selected_option_id",
    )
    review: Mapped["Review | None"] = relationship("Review", back_populates="order_item", uselist=False)

    def get_subtotal(self) -> int:
        return self.unit_price * self.quantity

    def can_be_reviewed(self) -> bool:
        return self.order.status == "Completed" and self.order.customer_id is not None


class SelectedOption(Base):
    __tablename__ = "selected_options"
    __table_args__ = (CheckConstraint("surcharge >= 0", name="ck_selected_options_surcharge"),)

    selected_option_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    option_id: Mapped[int | None] = mapped_column(
        ForeignKey("customization_options.option_id", ondelete="SET NULL"), nullable=True
    )
    cart_item_id: Mapped[int | None] = mapped_column(
        ForeignKey("cart_items.cart_item_id", ondelete="CASCADE"), nullable=True
    )
    order_item_id: Mapped[int | None] = mapped_column(
        ForeignKey("order_items.order_item_id", ondelete="CASCADE"), nullable=True
    )
    option_name: Mapped[str] = mapped_column(String(100), nullable=False)
    value: Mapped[str] = mapped_column(String(255), nullable=False)
    surcharge: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    cart_item: Mapped["CartItem | None"] = relationship("CartItem", back_populates="selected_options")
    order_item: Mapped["OrderItem | None"] = relationship("OrderItem", back_populates="selected_options")


class Payment(Base):
    __tablename__ = "payments"
    __table_args__ = (
        CheckConstraint("method IN ('bank_transfer', 'cod')", name="ck_payments_method"),
        CheckConstraint("amount >= 0", name="ck_payments_amount"),
    )

    payment_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.order_id", ondelete="CASCADE"), unique=True, nullable=False
    )
    method: Mapped[str] = mapped_column(String(30), nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False)
    amount: Mapped[int] = mapped_column(Integer, nullable=False)
    transfer_reference: Mapped[str | None] = mapped_column(String(64), nullable=True)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    order: Mapped["Order"] = relationship(back_populates="payment")


class Shipment(Base):
    __tablename__ = "shipments"

    shipment_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.order_id", ondelete="CASCADE"), unique=True, nullable=False
    )
    carrier: Mapped[str] = mapped_column(String(100), nullable=False)
    tracking_code: Mapped[str] = mapped_column(String(100), nullable=False)
    shipped_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow)

    order: Mapped["Order"] = relationship(back_populates="shipment")
