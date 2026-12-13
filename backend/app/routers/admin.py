from datetime import date, timedelta

from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_owner
from app.integrations.shipping import get_shipping_provider
from app.models.accounts import User, utcnow
from app.schemas.catalog import (
    CustomizationOptionSaveSchema,
    ProductCreateSchema,
    ProductMetadataUpdateSchema,
    ProductVisibilitySchema,
    StockAdjustSchema,
)
from app.schemas.orders import RejectOrderSchema, ShipOrderSchema
from app.schemas.settings import (
    NotificationSettingsUpdateSchema,
    ReviewModerateSchema,
    ReviewReplySchema,
    ShopSettingsUpdateSchema,
)
from app.serializers import (
    serialize_category,
    serialize_notification_log,
    serialize_notification_settings,
    serialize_option,
    serialize_order_detail,
    serialize_order_summary,
    serialize_product,
    serialize_review,
    serialize_shop_settings,
    serialize_stock_record,
)
from app.services import catalog_service, notification_service, order_service, review_report_service

router = APIRouter(prefix="/api/admin", tags=["Owner & Admin Management"])


# --- Products (O1, O2) ---
@router.get("/products")
def admin_list_products(owner: User = Depends(require_owner), db: Session = Depends(get_db)):
    products = catalog_service.list_all_products(db)
    return {"products": [serialize_product(p, include_stock_fields=True) for p in products]}


@router.post("/products/upload-image")
async def admin_upload_product_image(
    file: UploadFile = File(...),
    owner: User = Depends(require_owner),
):
    path = await catalog_service.upload_product_image(file)
    return {"image_path": path}


@router.get("/products/{product_id}")
def admin_get_product_for_edit(product_id: int, owner: User = Depends(require_owner), db: Session = Depends(get_db)):
    res = catalog_service.get_product_for_edit(db, product_id)
    return {
        "product": serialize_product(res["product"], include_stock_fields=True),
        "categories": [serialize_category(c) for c in res["categories"]],
    }


@router.post("/products", status_code=status.HTTP_201_CREATED)
def admin_create_product(
    payload: ProductCreateSchema,
    owner: User = Depends(require_owner),
    db: Session = Depends(get_db),
):
    product = catalog_service.create_product(db, payload)
    return {"product": serialize_product(product, include_stock_fields=True)}


@router.put("/products/{product_id}")
def admin_edit_product(
    product_id: int,
    payload: ProductMetadataUpdateSchema,
    owner: User = Depends(require_owner),
    db: Session = Depends(get_db),
):
    product = catalog_service.edit_product_metadata(db, product_id, payload)
    return {"product": serialize_product(product, include_stock_fields=True)}


@router.patch("/products/{product_id}/visibility")
def admin_toggle_visibility(
    product_id: int,
    payload: ProductVisibilitySchema,
    owner: User = Depends(require_owner),
    db: Session = Depends(get_db),
):
    product = catalog_service.toggle_product_visibility(db, product_id, payload.is_published)
    return {"product": serialize_product(product, include_stock_fields=True)}


@router.delete("/products/{product_id}")
def admin_delete_product(
    product_id: int,
    owner: User = Depends(require_owner),
    db: Session = Depends(get_db),
):
    outcome = catalog_service.delete_or_hide_product(db, product_id)
    return {"outcome": outcome}


@router.get("/products/{product_id}/options")
def admin_get_options(product_id: int, owner: User = Depends(require_owner), db: Session = Depends(get_db)):
    res = catalog_service.get_customization_options(db, product_id)
    return {
        "product": serialize_product(res["product"], include_stock_fields=True),
        "options": [serialize_option(o) for o in res["options"]],
    }


@router.post("/products/{product_id}/options")
def admin_save_option(
    product_id: int,
    payload: CustomizationOptionSaveSchema,
    owner: User = Depends(require_owner),
    db: Session = Depends(get_db),
):
    opt = catalog_service.save_customization_option(db, product_id, payload)
    return {"option": serialize_option(opt)}


@router.delete("/options/{option_id}")
def admin_delete_option(
    option_id: int,
    owner: User = Depends(require_owner),
    db: Session = Depends(get_db),
):
    catalog_service.delete_customization_option(db, option_id)
    return {"message": "Option deleted."}


# --- Stock (O3) ---
@router.get("/stock")
def admin_stock_list(owner: User = Depends(require_owner), db: Session = Depends(get_db)):
    res = catalog_service.get_stock_list(db)
    return {
        "products": [serialize_product(p, include_stock_fields=True) for p in res["products"]],
        "low_stock_threshold": res["low_stock_threshold"],
        "last_changes": res["last_changes"],
    }


@router.get("/stock/low")
def admin_low_stock(owner: User = Depends(require_owner), db: Session = Depends(get_db)):
    products = catalog_service.get_low_stock_products(db)
    return {"products": [serialize_product(p, include_stock_fields=True) for p in products]}


@router.get("/stock/{product_id}")
def admin_stock_details(product_id: int, owner: User = Depends(require_owner), db: Session = Depends(get_db)):
    res = catalog_service.get_stock_details(db, product_id)
    return {
        "product": serialize_product(res["product"], include_stock_fields=True),
        "history": [serialize_stock_record(r) for r in res["history"]],
    }


@router.put("/stock/{product_id}")
def admin_adjust_stock(
    product_id: int,
    payload: StockAdjustSchema,
    owner: User = Depends(require_owner),
    db: Session = Depends(get_db),
):
    res = catalog_service.adjust_stock(db, product_id, payload)
    return {
        "product": serialize_product(res["product"], include_stock_fields=True),
        "history": [serialize_stock_record(r) for r in res["history"]],
    }


# --- Orders, Payment & Shipment (O4..O9) ---
@router.get("/orders")
def admin_filter_orders(
    status_filter: str | None = Query(default=None, alias="status"),
    payment_status: str | None = Query(default=None),
    date_from: date | None = Query(default=None),
    date_to: date | None = Query(default=None),
    owner: User = Depends(require_owner),
    db: Session = Depends(get_db),
):
    orders = order_service.filter_orders(db, status_filter, payment_status, date_from, date_to)
    return {"orders": [serialize_order_summary(o) for o in orders]}


@router.get("/orders/{order_id}")
def admin_order_details(order_id: int, owner: User = Depends(require_owner), db: Session = Depends(get_db)):
    res = order_service.get_owner_order_details(db, order_id)
    shop = notification_service.get_shop_settings(db)
    carrier_api_enabled = get_shipping_provider(shop.shipping_provider).is_api_enabled
    return {
        "order": serialize_order_detail(res["order"]),
        "allowed_actions": res["allowed_actions"],
        "carrier_api_enabled": carrier_api_enabled,
    }


@router.post("/orders/{order_id}/confirm")
def admin_confirm_order(order_id: int, owner: User = Depends(require_owner), db: Session = Depends(get_db)):
    order = order_service.confirm_order(db, order_id)
    return {
        "order": serialize_order_detail(order),
        "allowed_actions": order_service.compute_allowed_actions(order),
    }


@router.post("/orders/{order_id}/reject")
def admin_reject_order(
    order_id: int,
    payload: RejectOrderSchema,
    owner: User = Depends(require_owner),
    db: Session = Depends(get_db),
):
    order = order_service.reject_order(db, order_id, payload)
    return {
        "order": serialize_order_detail(order),
        "allowed_actions": order_service.compute_allowed_actions(order),
    }


@router.post("/orders/{order_id}/mark-paid")
def admin_mark_paid(order_id: int, owner: User = Depends(require_owner), db: Session = Depends(get_db)):
    order = order_service.mark_order_paid(db, order_id)
    return {
        "order": serialize_order_detail(order),
        "allowed_actions": order_service.compute_allowed_actions(order),
    }


@router.post("/orders/{order_id}/cancel-unpaid")
def admin_cancel_unpaid(order_id: int, owner: User = Depends(require_owner), db: Session = Depends(get_db)):
    order = order_service.cancel_unpaid_order(db, order_id)
    return {
        "order": serialize_order_detail(order),
        "allowed_actions": order_service.compute_allowed_actions(order),
    }


@router.post("/orders/{order_id}/start-preparation")
def admin_start_preparation(order_id: int, owner: User = Depends(require_owner), db: Session = Depends(get_db)):
    order = order_service.start_preparation(db, order_id)
    return {
        "order": serialize_order_detail(order),
        "allowed_actions": order_service.compute_allowed_actions(order),
    }


@router.post("/orders/{order_id}/ship")
def admin_ship_manual(
    order_id: int,
    payload: ShipOrderSchema,
    owner: User = Depends(require_owner),
    db: Session = Depends(get_db),
):
    order = order_service.ship_order_manual(db, order_id, payload)
    return {
        "order": serialize_order_detail(order),
        "allowed_actions": order_service.compute_allowed_actions(order),
    }


@router.post("/orders/{order_id}/ship-via-api")
def admin_ship_via_api(order_id: int, owner: User = Depends(require_owner), db: Session = Depends(get_db)):
    order = order_service.ship_order_via_api(db, order_id)
    return {
        "order": serialize_order_detail(order),
        "allowed_actions": order_service.compute_allowed_actions(order),
    }


@router.post("/orders/{order_id}/complete")
def admin_complete_order(order_id: int, owner: User = Depends(require_owner), db: Session = Depends(get_db)):
    order = order_service.complete_order(db, order_id)
    return {
        "order": serialize_order_detail(order),
        "allowed_actions": order_service.compute_allowed_actions(order),
    }


# --- Reviews (O10) ---
@router.get("/reviews")
def admin_list_reviews(
    status_filter: str | None = Query(default=None, alias="status"),
    owner: User = Depends(require_owner),
    db: Session = Depends(get_db),
):
    reviews = review_report_service.list_reviews(db, status_filter)
    return {"reviews": [serialize_review(r) for r in reviews]}


@router.get("/reviews/{review_id}")
def admin_review_details(review_id: int, owner: User = Depends(require_owner), db: Session = Depends(get_db)):
    review = review_report_service.get_review_details(db, review_id)
    return {"review": serialize_review(review)}


@router.post("/reviews/{review_id}/moderate")
def admin_moderate_review(
    review_id: int,
    payload: ReviewModerateSchema,
    owner: User = Depends(require_owner),
    db: Session = Depends(get_db),
):
    review = review_report_service.moderate_review(db, review_id, payload)
    return {"review": serialize_review(review)}


@router.post("/reviews/{review_id}/reply")
def admin_reply_review(
    review_id: int,
    payload: ReviewReplySchema,
    owner: User = Depends(require_owner),
    db: Session = Depends(get_db),
):
    review = review_report_service.reply_to_review(db, review_id, payload)
    return {"review": serialize_review(review)}


# --- Reports (O11) ---
@router.get("/reports/sales")
def admin_sales_report(
    date_from: date | None = Query(default=None),
    date_to: date | None = Query(default=None),
    owner: User = Depends(require_owner),
    db: Session = Depends(get_db),
):
    today = utcnow().date()
    d_from = date_from or (today - timedelta(days=30))
    d_to = date_to or today
    report = review_report_service.generate_sales_report(db, d_from, d_to)
    return {
        **report,
        "low_stock_products": [serialize_product(p, include_stock_fields=True) for p in report["low_stock_products"]],
    }


# --- Shop Settings (A1) & Notification Settings (A2) ---
@router.get("/settings/shop")
def admin_get_shop_settings(owner: User = Depends(require_owner), db: Session = Depends(get_db)):
    return {"settings": serialize_shop_settings(notification_service.get_shop_settings(db))}


@router.put("/settings/shop")
def admin_save_shop_settings(
    payload: ShopSettingsUpdateSchema,
    owner: User = Depends(require_owner),
    db: Session = Depends(get_db),
):
    updated = notification_service.update_shop_settings(db, payload)
    return {"settings": serialize_shop_settings(updated)}


@router.get("/settings/notifications")
def admin_get_notification_settings(owner: User = Depends(require_owner), db: Session = Depends(get_db)):
    return {"settings": serialize_notification_settings(notification_service.get_notification_settings(db))}


@router.put("/settings/notifications")
def admin_save_notification_settings(
    payload: NotificationSettingsUpdateSchema,
    owner: User = Depends(require_owner),
    db: Session = Depends(get_db),
):
    updated = notification_service.save_and_test_notification_settings(db, payload, admin_email=owner.email)
    return {
        "settings": serialize_notification_settings(updated),
        "message": f"Test email sent to {owner.email} and notification settings saved.",
    }


@router.get("/notifications/logs")
def admin_notification_logs(owner: User = Depends(require_owner), db: Session = Depends(get_db)):
    from sqlalchemy import select
    from app.models.settings import NotificationLog

    logs = db.scalars(select(NotificationLog).order_by(NotificationLog.created_at.desc()).limit(50)).all()
    return {"logs": [serialize_notification_log(l) for l in logs]}


@router.post("/notifications/retry")
def admin_retry_notifications(owner: User = Depends(require_owner), db: Session = Depends(get_db)):
    retried = notification_service.retry_failed_notifications(db)
    return {"retried_count": len(retried)}
