from datetime import date, datetime, time, timedelta
import re
import secrets

from fastapi import HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.orm import Session, selectinload

from app.integrations.payment import get_payment_provider
from app.integrations.shipping import get_shipping_provider
from app.models.accounts import User, utcnow
from app.models.cart import Cart, CartItem
from app.models.catalog import Product, StockRecord
from app.models.orders import Order, OrderItem, Payment, SelectedOption, Shipment
from app.schemas.orders import PlaceOrderSchema, RejectOrderSchema, ShipOrderSchema
from app.services.cart_service import get_or_create_cart
from app.services.notification_service import get_shop_settings, send_notification

VN_PHONE_RE = re.compile(r"^(0|\+84)\d{8,11}$")


def _generate_order_code(db: Session) -> str:
    for _ in range(10):
        code = f"HM-{utcnow().strftime('%y%m%d')}-{secrets.token_hex(2).upper()}"
        exists = db.scalar(select(Order.order_id).where(Order.order_code == code))
        if not exists:
            return code
    return f"HM-{secrets.token_hex(5).upper()}"


def _load_order(db: Session, order_id: int) -> Order:
    order = db.scalar(
        select(Order)
        .options(
            selectinload(Order.items).selectinload(OrderItem.selected_options),
            selectinload(Order.items).selectinload(OrderItem.product),
            selectinload(Order.items).selectinload(OrderItem.review),
            selectinload(Order.payment),
            selectinload(Order.shipment),
        )
        .where(Order.order_id == order_id)
        .execution_options(populate_existing=True)
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")
    return order


def place_order(
    db: Session,
    user: User | None,
    guest_session_id: str | None,
    payload: PlaceOrderSchema,
) -> tuple[Order, dict]:
    if not VN_PHONE_RE.match(payload.phone.strip()):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Vietnamese phone number.")

    shop = get_shop_settings(db)
    enabled_methods = shop.get_enabled_payment_methods()
    if payload.payment_method not in enabled_methods:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Selected payment method is not enabled by the shop.",
        )

    cart = get_or_create_cart(db, user, guest_session_id)
    if not cart.items:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Your cart is empty.")

    # Atomic stock reservation inside one transaction: prevents concurrent overselling.
    for item in cart.items:
        res = db.execute(
            update(Product)
            .where(
                Product.product_id == item.product_id,
                Product.is_published.is_(True),
                (Product.stock - Product.reserved_quantity) >= item.quantity,
            )
            .values(reserved_quantity=Product.reserved_quantity + item.quantity)
        )
        if res.rowcount != 1:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Insufficient stock for '{item.product.name}'. Please review your cart.",
            )

    items_total = sum(item.get_subtotal() for item in cart.items)
    shipping_fee = shop.shipping_fee
    grand_total = items_total + shipping_fee
    order_code = _generate_order_code(db)
    payment_deadline = (
        utcnow() + timedelta(hours=shop.payment_time_limit_hours)
        if payload.payment_method == "bank_transfer"
        else None
    )

    order = Order(
        order_code=order_code,
        customer_id=user.user_id if (user and user.role == "customer") else None,
        recipient_name=payload.recipient_name,
        phone=payload.phone.strip(),
        email=str(payload.email).lower(),
        shipping_address=payload.shipping_address,
        status="Pending Confirmation",
        items_total=items_total,
        shipping_fee=shipping_fee,
        total=grand_total,
        payment_deadline=payment_deadline,
    )
    db.add(order)
    db.flush()

    for cart_item in cart.items:
        order_item = OrderItem(
            order_id=order.order_id,
            product_id=cart_item.product_id,
            product_name=cart_item.product.name,
            unit_price=cart_item.get_unit_price(),
            quantity=cart_item.quantity,
        )
        db.add(order_item)
        db.flush()
        for opt in cart_item.selected_options:
            db.add(
                SelectedOption(
                    option_id=opt.option_id,
                    order_item_id=order_item.order_item_id,
                    option_name=opt.option_name,
                    value=opt.value,
                    surcharge=opt.surcharge,
                )
            )

    payment = Payment(
        order_id=order.order_id,
        method=payload.payment_method,
        status="Awaiting Payment",
        amount=grand_total,
    )
    payment_provider = get_payment_provider(shop.payment_provider)
    instructions = payment_provider.initiate_payment(order, payment, shop)
    db.add(payment)

    # Clear cart
    for c_item in list(cart.items):
        db.delete(c_item)
    cart.updated_at = utcnow()

    db.commit()
    loaded = _load_order(db, order.order_id)

    # Dispatch N1 after commit so notifications never fire for rolled-back orders
    send_notification(db, loaded.email, "order_placed", {"order_code": loaded.order_code, "total": loaded.total})
    return loaded, instructions


def track_order(db: Session, order_code: str, email: str) -> Order:
    order = db.scalar(
        select(Order)
        .options(
            selectinload(Order.items).selectinload(OrderItem.selected_options),
            selectinload(Order.items).selectinload(OrderItem.product),
            selectinload(Order.payment),
            selectinload(Order.shipment),
        )
        .where(Order.order_code == order_code.strip().upper(), Order.email == email.strip().lower())
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")
    return order


def get_customer_orders(db: Session, customer_id: int) -> list[Order]:
    return list(
        db.scalars(
            select(Order)
            .options(selectinload(Order.payment))
            .where(Order.customer_id == customer_id)
            .order_by(Order.created_at.desc(), Order.order_id.desc())
        ).all()
    )


def get_customer_order_details(db: Session, customer_id: int, order_id: int) -> dict:
    order = _load_order(db, order_id)
    if order.customer_id != customer_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")
    review_actions: dict[int, str] = {}
    for item in order.items:
        if item.can_be_reviewed():
            review_actions[item.order_item_id] = "edit" if item.review else "write"
    return {"order": order, "review_actions": review_actions}


def filter_orders(
    db: Session,
    status_filter: str | None = None,
    payment_status: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> list[Order]:
    stmt = select(Order).options(selectinload(Order.payment)).join(Payment)
    if status_filter:
        stmt = stmt.where(Order.status == status_filter)
    if payment_status:
        stmt = stmt.where(Payment.status == payment_status)
    if date_from:
        stmt = stmt.where(Order.created_at >= datetime.combine(date_from, time.min))
    if date_to:
        stmt = stmt.where(Order.created_at <= datetime.combine(date_to, time.max))
    stmt = stmt.order_by(Order.created_at.desc(), Order.order_id.desc())
    return list(db.scalars(stmt).all())


def compute_allowed_actions(order: Order) -> list[str]:
    actions: list[str] = []
    p_status = order.payment.status if order.payment else ""
    if order.status == "Pending Confirmation":
        actions.extend(["confirm", "reject"])
    if order.status not in {"Rejected", "Cancelled", "Completed"} and p_status in {"Awaiting Payment", "Pay on Delivery"}:
        actions.append("mark_paid")
    if (
        order.payment
        and order.payment.method == "bank_transfer"
        and p_status == "Awaiting Payment"
        and order.status in {"Pending Confirmation", "Confirmed", "In Preparation"}
    ):
        actions.append("cancel")
    if order.status == "Confirmed" and (p_status == "Paid" or (order.payment and order.payment.method == "cod")):
        actions.append("start_preparation")
    if order.status == "In Preparation" and (p_status == "Paid" or (order.payment and order.payment.method == "cod")):
        actions.append("ship")
    if order.status == "Shipped":
        actions.append("complete")
    return actions


def get_owner_order_details(db: Session, order_id: int) -> dict:
    order = _load_order(db, order_id)
    return {"order": order, "allowed_actions": compute_allowed_actions(order)}


def _release_reserved_stock(db: Session, order: Order) -> None:
    for item in order.items:
        product = db.get(Product, item.product_id)
        if product:
            product.reserved_quantity = max(0, product.reserved_quantity - item.quantity)


def confirm_order(db: Session, order_id: int) -> Order:
    order = _load_order(db, order_id)
    if not order.can_change_to("Confirmed"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Order cannot be confirmed in its current state.")
    order.status = "Confirmed"
    db.commit()
    send_notification(db, order.email, "order_confirmed", {"order_code": order.order_code})
    return _load_order(db, order_id)


def reject_order(db: Session, order_id: int, payload: RejectOrderSchema) -> Order:
    order = _load_order(db, order_id)
    if not order.can_change_to("Rejected"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only pending orders can be rejected.")
    shop = get_shop_settings(db)
    order.status = "Rejected"
    order.rejection_reason = payload.reason
    if order.payment:
        get_payment_provider(shop.payment_provider).cancel_payment(order.payment)
    _release_reserved_stock(db, order)
    db.commit()
    send_notification(db, order.email, "order_rejected", {"order_code": order.order_code, "reason": payload.reason})
    return _load_order(db, order_id)


def mark_order_paid(db: Session, order_id: int) -> Order:
    order = _load_order(db, order_id)
    if order.status in {"Rejected", "Cancelled", "Completed"}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot mark inactive/completed order as paid.")
    if not order.payment or order.payment.status not in {"Awaiting Payment", "Pay on Delivery"}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Payment is already paid or cancelled.")
    shop = get_shop_settings(db)
    get_payment_provider(shop.payment_provider).confirm_payment(order.payment)
    db.commit()
    return _load_order(db, order_id)


def cancel_unpaid_order(db: Session, order_id: int) -> Order:
    order = _load_order(db, order_id)
    if (
        not order.payment
        or order.payment.method != "bank_transfer"
        or order.payment.status != "Awaiting Payment"
        or order.status in {"Shipped", "Completed", "Rejected", "Cancelled"}
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only unshipped unpaid bank-transfer orders can be cancelled.",
        )
    shop = get_shop_settings(db)
    order.status = "Cancelled"
    get_payment_provider(shop.payment_provider).cancel_payment(order.payment)
    _release_reserved_stock(db, order)
    db.commit()
    send_notification(db, order.email, "order_cancelled", {"order_code": order.order_code})
    return _load_order(db, order_id)


def start_preparation(db: Session, order_id: int) -> Order:
    order = _load_order(db, order_id)
    if not order.can_change_to("In Preparation"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Order must be Confirmed first.")
    p_status = order.payment.status if order.payment else ""
    if order.payment and order.payment.method == "bank_transfer" and p_status != "Paid":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Bank-transfer order must be marked Paid first.")
    order.status = "In Preparation"
    db.commit()
    lead_time = max((item.product.lead_time_days for item in order.items if item.product), default=1)
    send_notification(
        db,
        order.email,
        "order_in_preparation",
        {"order_code": order.order_code, "lead_time_days": lead_time},
    )
    return _load_order(db, order_id)


def _finalize_shipment(db: Session, order: Order, carrier: str, tracking_code: str) -> Order:
    if not order.can_change_to("Shipped"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Order must be In Preparation before shipping.")
    if order.payment and order.payment.method == "bank_transfer" and order.payment.status != "Paid":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Bank-transfer order must be Paid before shipping.")

    for item in order.items:
        product = db.get(Product, item.product_id)
        if not product or product.stock < item.quantity:
            db.rollback()
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient physical stock to ship.")
        product.stock -= item.quantity
        product.reserved_quantity = max(0, product.reserved_quantity - item.quantity)
        db.add(
            StockRecord(
                product_id=product.product_id,
                change=-item.quantity,
                stock_after=product.stock,
                reason=f"Shipped order {order.order_code}",
            )
        )

    shipment = Shipment(order_id=order.order_id, carrier=carrier, tracking_code=tracking_code)
    db.add(shipment)
    order.status = "Shipped"
    db.commit()
    send_notification(
        db,
        order.email,
        "order_shipped",
        {"order_code": order.order_code, "carrier": carrier, "tracking_code": tracking_code},
    )
    return _load_order(db, order.order_id)


def ship_order_manual(db: Session, order_id: int, payload: ShipOrderSchema) -> Order:
    order = _load_order(db, order_id)
    return _finalize_shipment(db, order, payload.carrier, payload.tracking_code)


def ship_order_via_api(db: Session, order_id: int) -> Order:
    order = _load_order(db, order_id)
    shop = get_shop_settings(db)
    provider = get_shipping_provider(shop.shipping_provider)
    if not provider.is_api_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No shipping carrier API is configured in Shop Settings.",
        )
    carrier, tracking_code = provider.create_shipment(order)
    return _finalize_shipment(db, order, carrier, tracking_code)


def complete_order(db: Session, order_id: int) -> Order:
    order = _load_order(db, order_id)
    if not order.can_change_to("Completed"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only Shipped orders can be completed.")
    shop = get_shop_settings(db)
    order.status = "Completed"
    order.completed_at = utcnow()
    if order.payment and order.payment.method == "cod" and order.payment.status != "Paid":
        get_payment_provider(shop.payment_provider).confirm_payment(order.payment)
    db.commit()
    send_notification(db, order.email, "order_completed", {"order_code": order.order_code})
    return _load_order(db, order_id)
