from datetime import date, datetime, time

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.models.accounts import Customer, User, utcnow
from app.models.orders import Order, OrderItem
from app.models.reviews import Review
from app.schemas.settings import ReviewModerateSchema, ReviewReplySchema, ReviewSubmitSchema
from app.services.catalog_service import get_low_stock_products
from app.services.notification_service import get_shop_settings


def get_review_form_data(db: Session, customer: User, order_item_id: int) -> dict:
    order_item = db.scalar(
        select(OrderItem)
        .options(selectinload(OrderItem.order), selectinload(OrderItem.product), selectinload(OrderItem.review))
        .where(OrderItem.order_item_id == order_item_id)
    )
    if not order_item or order_item.order.customer_id != customer.user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Purchased item not found.")
    if not order_item.can_be_reviewed():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only items in completed orders can be reviewed.",
        )
    return {
        "order_item": order_item,
        "order_code": order_item.order.order_code,
        "product": order_item.product,
        "existing_review": order_item.review,
    }


def submit_or_edit_review(
    db: Session, customer: User, order_item_id: int, payload: ReviewSubmitSchema
) -> Review:
    data = get_review_form_data(db, customer, order_item_id)
    order_item: OrderItem = data["order_item"]
    shop = get_shop_settings(db)
    target_status = "Published" if shop.review_moderation == "automatic" else "Pending"

    review = data["existing_review"]
    if review:
        review.rating = payload.rating
        review.comment = payload.comment
        review.status = target_status
    else:
        review = Review(
            product_id=order_item.product_id,
            customer_id=customer.user_id,
            order_item_id=order_item_id,
            rating=payload.rating,
            comment=payload.comment,
            status=target_status,
        )
        db.add(review)
    db.commit()
    db.refresh(review)
    return review


def list_reviews(db: Session, status_filter: str | None = None) -> list[Review]:
    stmt = (
        select(Review)
        .options(selectinload(Review.product), selectinload(Review.customer).selectinload(Customer.user))
        .order_by(Review.created_at.desc(), Review.review_id.desc())
    )
    if status_filter:
        stmt = stmt.where(Review.status == status_filter)
    return list(db.scalars(stmt).all())


def get_review_details(db: Session, review_id: int) -> Review:
    review = db.scalar(
        select(Review)
        .options(selectinload(Review.product), selectinload(Review.customer).selectinload(Customer.user))
        .where(Review.review_id == review_id)
        .execution_options(populate_existing=True)
    )
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found.")
    return review


def moderate_review(db: Session, review_id: int, payload: ReviewModerateSchema) -> Review:
    review = get_review_details(db, review_id)
    review.status = "Published" if payload.action == "approve" else "Hidden"
    db.commit()
    return get_review_details(db, review_id)


def reply_to_review(db: Session, review_id: int, payload: ReviewReplySchema) -> Review:
    review = get_review_details(db, review_id)
    review.reply = payload.reply_text
    review.replied_at = utcnow()
    db.commit()
    return get_review_details(db, review_id)


def generate_sales_report(db: Session, date_from: date, date_to: date) -> dict:
    if date_from > date_to:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Start date cannot be after end date.")
    start_dt = datetime.combine(date_from, time.min)
    end_dt = datetime.combine(date_to, time.max)

    order_count = (
        db.scalar(
            select(func.count(Order.order_id)).where(
                Order.created_at >= start_dt,
                Order.created_at <= end_dt,
                Order.status.notin_(["Rejected", "Cancelled"]),
            )
        )
        or 0
    )

    pending_count = (
        db.scalar(select(func.count(Order.order_id)).where(Order.status == "Pending Confirmation")) or 0
    )

    revenue = (
        db.scalar(
            select(func.coalesce(func.sum(Order.total), 0)).where(
                Order.status == "Completed",
                Order.completed_at >= start_dt,
                Order.completed_at <= end_dt,
            )
        )
        or 0
    )

    best_seller_rows = db.execute(
        select(OrderItem.product_name, func.sum(OrderItem.quantity).label("qty"))
        .join(Order, OrderItem.order_id == Order.order_id)
        .where(
            Order.status == "Completed",
            Order.completed_at >= start_dt,
            Order.completed_at <= end_dt,
        )
        .group_by(OrderItem.product_name)
        .order_by(func.sum(OrderItem.quantity).desc())
        .limit(settings.BEST_SELLER_LIMIT)
    ).all()

    best_sellers = [{"product_name": row[0], "quantity": int(row[1])} for row in best_seller_rows]
    low_stock_products = get_low_stock_products(db)

    return {
        "date_from": date_from.isoformat(),
        "date_to": date_to.isoformat(),
        "order_count": int(order_count),
        "revenue": int(revenue),
        "pending_count": int(pending_count),
        "best_sellers": best_sellers,
        "low_stock_products": low_stock_products,
    }
