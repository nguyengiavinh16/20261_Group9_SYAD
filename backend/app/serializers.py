from app.models.accounts import User
from app.models.cart import Cart
from app.models.catalog import Category, CustomizationOption, Product, StockRecord
from app.models.orders import Order, OrderItem, Payment, Shipment
from app.models.reviews import Review
from app.models.settings import NotificationLog, NotificationSettings, ShopSettings


def serialize_user(user: User) -> dict:
    data = {
        "user_id": user.user_id,
        "full_name": user.full_name,
        "email": user.email,
        "phone": user.phone,
        "role": user.role,
        "created_at": user.created_at.isoformat(),
    }
    if user.role == "customer" and user.customer_profile:
        data["shipping_details"] = user.customer_profile.get_shipping_details()
    return data


def serialize_category(cat: Category) -> dict:
    return {
        "category_id": cat.category_id,
        "name": cat.name,
        "description": cat.description or "",
    }


def serialize_option(opt: CustomizationOption) -> dict:
    return {
        "option_id": opt.option_id,
        "product_id": opt.product_id,
        "name": opt.name,
        "type": opt.type,
        "allowed_values": opt.allowed_values or [],
        "max_length": opt.max_length,
        "surcharge": opt.surcharge,
        "is_required": opt.is_required,
    }


def serialize_product(p: Product, include_stock_fields: bool = False) -> dict:
    data = {
        "product_id": p.product_id,
        "category_id": p.category_id,
        "category_name": p.category.name if p.category else "",
        "name": p.name,
        "description": p.description,
        "price": p.price,
        "images": p.images or [],
        "lead_time_days": p.lead_time_days,
        "available_stock": p.available_stock,
        "is_in_stock": p.is_in_stock,
        "is_published": p.is_published,
        "created_at": p.created_at.isoformat(),
    }
    if include_stock_fields:
        data["stock"] = p.stock
        data["reserved_quantity"] = p.reserved_quantity
    return data


def serialize_stock_record(r: StockRecord) -> dict:
    return {
        "record_id": r.record_id,
        "product_id": r.product_id,
        "change": r.change,
        "stock_after": r.stock_after,
        "reason": r.reason,
        "created_at": r.created_at.isoformat(),
    }


def serialize_cart(cart: Cart) -> dict:
    items = []
    total = 0
    item_count = 0
    for item in cart.items:
        unit_price = item.get_unit_price()
        subtotal = item.get_subtotal()
        total += subtotal
        item_count += item.quantity
        items.append(
            {
                "cart_item_id": item.cart_item_id,
                "product_id": item.product_id,
                "product_name": item.product.name,
                "product_image": (item.product.images or [""])[0] if item.product.images else "",
                "base_price": item.product.price,
                "unit_price": unit_price,
                "quantity": item.quantity,
                "available_stock": item.product.available_stock,
                "subtotal": subtotal,
                "selected_options": [
                    {
                        "selected_option_id": o.selected_option_id,
                        "option_id": o.option_id,
                        "option_name": o.option_name,
                        "value": o.value,
                        "surcharge": o.surcharge,
                    }
                    for o in item.selected_options
                ],
            }
        )
    return {
        "cart_id": cart.cart_id,
        "items": items,
        "total": total,
        "item_count": item_count,
    }


def serialize_payment(p: Payment | None) -> dict | None:
    if not p:
        return None
    return {
        "payment_id": p.payment_id,
        "method": p.method,
        "status": p.status,
        "amount": p.amount,
        "transfer_reference": p.transfer_reference,
        "paid_at": p.paid_at.isoformat() if p.paid_at else None,
    }


def serialize_shipment(s: Shipment | None) -> dict | None:
    if not s:
        return None
    return {
        "shipment_id": s.shipment_id,
        "carrier": s.carrier,
        "tracking_code": s.tracking_code,
        "shipped_at": s.shipped_at.isoformat(),
    }


def serialize_order_summary(o: Order) -> dict:
    return {
        "order_id": o.order_id,
        "order_code": o.order_code,
        "recipient_name": o.recipient_name,
        "email": o.email,
        "status": o.status,
        "total": o.total,
        "payment_method": o.payment.method if o.payment else None,
        "payment_status": o.payment.status if o.payment else None,
        "created_at": o.created_at.isoformat(),
    }


def serialize_order_detail(o: Order) -> dict:
    lead_time = max((item.product.lead_time_days for item in o.items if item.product), default=1)
    return {
        "order_id": o.order_id,
        "order_code": o.order_code,
        "customer_id": o.customer_id,
        "recipient_name": o.recipient_name,
        "phone": o.phone,
        "email": o.email,
        "shipping_address": o.shipping_address,
        "status": o.status,
        "items_total": o.items_total,
        "shipping_fee": o.shipping_fee,
        "total": o.total,
        "payment_deadline": o.payment_deadline.isoformat() if o.payment_deadline else None,
        "rejection_reason": o.rejection_reason,
        "lead_time_days": lead_time,
        "created_at": o.created_at.isoformat(),
        "completed_at": o.completed_at.isoformat() if o.completed_at else None,
        "items": [
            {
                "order_item_id": item.order_item_id,
                "product_id": item.product_id,
                "product_name": item.product_name,
                "unit_price": item.unit_price,
                "quantity": item.quantity,
                "subtotal": item.get_subtotal(),
                "selected_options": [
                    {
                        "option_name": opt.option_name,
                        "value": opt.value,
                        "surcharge": opt.surcharge,
                    }
                    for opt in item.selected_options
                ],
            }
            for item in o.items
        ],
        "payment": serialize_payment(o.payment),
        "shipment": serialize_shipment(o.shipment),
    }


def serialize_review(r: Review) -> dict:
    return {
        "review_id": r.review_id,
        "product_id": r.product_id,
        "product_name": r.product.name if r.product else "",
        "customer_id": r.customer_id,
        "customer_name": r.customer.user.full_name if (r.customer and r.customer.user) else "Customer",
        "order_item_id": r.order_item_id,
        "rating": r.rating,
        "comment": r.comment,
        "status": r.status,
        "reply": r.reply,
        "created_at": r.created_at.isoformat(),
        "replied_at": r.replied_at.isoformat() if r.replied_at else None,
    }


def serialize_shop_settings(s: ShopSettings) -> dict:
    return {
        "shop_name": s.shop_name,
        "shop_address": s.shop_address,
        "shop_phone": s.shop_phone,
        "shop_email": s.shop_email,
        "payment_provider": s.payment_provider,
        "bank_transfer_enabled": s.bank_transfer_enabled,
        "cod_enabled": s.cod_enabled,
        "enabled_payment_methods": s.get_enabled_payment_methods(),
        "bank_name": s.bank_name or "",
        "bank_account_number": s.bank_account_number or "",
        "bank_account_holder": s.bank_account_holder or "",
        "payment_time_limit_hours": s.payment_time_limit_hours,
        "shipping_provider": s.shipping_provider,
        "shipping_fee": s.shipping_fee,
        "low_stock_threshold": s.low_stock_threshold,
        "review_moderation": s.review_moderation,
        "privacy_policy": s.privacy_policy,
        "return_policy": s.return_policy,
    }


def serialize_notification_settings(n: NotificationSettings) -> dict:
    return {
        "provider": n.provider,
        "has_credentials": bool(n.credentials),
        "sender_name": n.sender_name,
        "sender_email": n.sender_email,
        "updated_at": n.updated_at.isoformat(),
    }


def serialize_notification_log(l: NotificationLog) -> dict:
    return {
        "log_id": l.log_id,
        "recipient_email": l.recipient_email,
        "event_type": l.event_type,
        "subject": l.subject,
        "status": l.status,
        "retry_count": l.retry_count,
        "last_error": l.last_error,
        "created_at": l.created_at.isoformat(),
    }
